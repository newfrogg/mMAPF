#!/usr/bin/env python3
"""
A/B Comparison: "our" solver (src/tv*) vs the original authors' implementation (external/).

Purpose
-------
The Topic 10 assignment requires the *core algorithms to be self-implemented*; the original
repos in `external/` (pibt2, lacam3, EECBS) are reference implementations used to check that
our re-implementations produce comparable solutions on identical instances (same map, same
scenario, same seeds). This script runs BOTH sides on matched instances and reports:

  - Success rate (solved AND independently validated trajectory)
  - Runtime median +/- IQR
  - Sum-of-costs / Lower-bound (suboptimality) median +/- IQR
  - Makespan median
  - Optimality gap (%) of ours vs reference
  - Mann-Whitney U two-sided p-values on runtime & suboptimality distributions
  - Verdict per configuration (PASS / WARN / FAIL) + overall summary

Two modes for the "ours" side
-----------------------------
1) Adapter mode (real usage once tv1/tv2/tv3 binaries exist):
       --ours-cmd "src/tv1/build/pibt {instance}"
   Our binary receives a JSON instance file path and MUST print a JSON result to stdout:

       instance JSON (input):  {
         "map": "/abs/path/map.map", "width": W, "height": H, "grid": ["..#.", ...],
         "starts": [[x, y], ...],        # (x, y) = (col, row), same convention as pibt2/lacam3
         "goals":  [[x, y], ...],
         "seed": 1, "time_limit_sec": 1, "max_timestep": 500
       }
       result JSON (output):   {
         "solved": true, "runtime_ms": 12.3,
         "sum_of_costs": 456,            # optional; recomputed from trajectory if missing
         "makespan": 12,                 # optional
         "trajectory": [[[x, y] x N agents], ...]   # one config per timestep, t=0 == starts
       }

   The script independently validates the trajectory (obstacles / vertex / edge conflicts)
   and computes the lower bound itself when the solver omits it.

2) Self-check mode (available TODAY, no custom binary needed):
       --ours <key-in-config.yaml>
   When `--ours` is a solver key from benchmarks/config.yaml, the script runs that reference
   solver on both sides. This exercises the whole comparison machinery (identical instances,
   parsing, validation, statistics) and must report identical solutions and p == 1.0.

Examples
--------
    # Self-check: machinery sanity (ours == ref), tiny instance
    python3 benchmarks/compare_with_reference.py \
        --ref pibt2_pibt --ours pibt2_pibt \
        --map random-32-32-10 --ns 10 --seeds 1,2 --time-limit 1 --selfcheck

    # Cross reference demo: LaCAM-swap vs EECBS on the same matched instances
    python3 benchmarks/compare_with_reference.py \
        --ref eecbs --ours lacam3_lacam_swap \
        --map random-32-32-20 --ns 20,30 --seeds 1,2,3 --time-limit 2

    # Real usage later: our tv1 solver vs original pibt2
    python3 benchmarks/compare_with_reference.py \
        --ref pibt2_pibt --ours-cmd "src/tv1/build/pibt {instance}" --ours-name tv1_pibt \
        --map random-32-32-10 --ns 10,20 --seeds 1,2,3 --time-limit 1

Outputs are written to benchmarks/results/compare/<tag>.{json,md}.
"""

import argparse
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import yaml  # noqa: E402
from scipy import stats as sps  # noqa: E402

import run_all as ra  # noqa: E402  (reuses loaders, validator, and reference backends)


# --------------------------------------------------------------------------------------
# Lower bound (BFS shortest path per agent, ignoring other agents) — independent of solvers
# --------------------------------------------------------------------------------------
def bfs_lower_bound(map_abs: Path, starts: Sequence[Tuple[int, int]], goals: Sequence[Tuple[int, int]]) -> Optional[int]:
    """SoC lower bound = sum over agents of BFS shortest start->goal distance (solo agent)."""
    _, _, blocked = ra.parse_movingai_map(map_abs)
    height, width = len(blocked), len(blocked[0])
    total = 0
    for (sx, sy), (gx, gy) in zip(starts, goals):
        if blocked[sy][sx] or blocked[gy][gx]:
            return None
        goal_pos = (gx, gy)
        dist = {goal_pos: 0}
        frontier = [goal_pos]
        found = None
        while frontier and found is None:
            nxt: List[Tuple[int, int]] = []
            for x, y in frontier:
                if (x, y) == (sx, sy):
                    found = dist[(x, y)]
                    break
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height and not blocked[ny][nx] and (nx, ny) not in dist:
                        dist[(nx, ny)] = dist[(x, y)] + 1
                        nxt.append((nx, ny))
            frontier = nxt
        if found is None:
            return None  # at least one agent can never reach its goal
        total += found
    return total


# --------------------------------------------------------------------------------------
# "Ours" adapter backend: JSON instance file in -> JSON result on stdout
# --------------------------------------------------------------------------------------
def run_ours(
    cmd_template: str,
    solver_name: str,
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
    max_timestep: int,
) -> Dict[str, Any]:
    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    pairs = ra.parse_movingai_scen(scen_abs, num_agents)
    width, height, blocked = ra.parse_movingai_map(map_abs)
    grid = ["".join("#" if b else "." for b in row) for row in blocked]
    instance = {
        "map": str(map_abs),
        "width": width,
        "height": height,
        "grid": grid,
        "starts": [[sx, sy] for sx, sy, _, _ in pairs],
        "goals": [[gx, gy] for _, _, gx, gy in pairs],
        "seed": seed,
        "time_limit_sec": time_limit_sec,
        "max_timestep": max_timestep,
    }

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmpdir:
        inst_file = Path(tmpdir) / "instance.json"
        inst_file.write_text(json.dumps(instance), encoding="utf-8")
        cmd = [part.format(instance=str(inst_file)) for part in cmd_template.split()]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=time_limit_sec + 10, cwd=REPO_ROOT)
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            wall_ms = (time.perf_counter() - t0) * 1000.0
            print(f"[ours:{solver_name}] FAILED to execute ({type(exc).__name__})")
            return ra.failed_record(solver_name, "ours_adapter", "ours", map_rel, num_agents, seed, wall_ms)
        wall_ms = (time.perf_counter() - t0) * 1000.0

    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        print(f"[ours:{solver_name}] stdout is not valid JSON:\n{proc.stdout[:400]}\nstderr: {proc.stderr[:400]}")
        return ra.failed_record(solver_name, "ours_adapter", "ours", map_rel, num_agents, seed, wall_ms)

    solved = bool(result.get("solved", False))
    starts = [(sx, sy) for sx, sy, _, _ in pairs]
    goals = [(gx, gy) for _, _, gx, gy in pairs]
    traj = [[tuple(pos) for pos in cfg] for cfg in (result.get("trajectory") or [])]
    validated = bool(solved and traj and ra.validate_trajectory(map_abs, starts, goals, traj))

    # Sum-of-costs / makespan: trust solver, else recompute from trajectory.
    soc = int(result.get("sum_of_costs", -1))
    makespan = int(result.get("makespan", -1))
    if solved and traj and validated:
        if soc < 0:
            soc = sum(min(len(path) - 1, max_timestep) for path in zip(*traj))
        if makespan < 0:
            makespan = len(traj) - 1
    runtime_ms = float(result.get("runtime_ms", wall_ms))

    # Lower bound & suboptimality (independent of the solver).
    lb = bfs_lower_bound(map_abs, starts, goals)
    subopt = (soc / lb) if (solved and lb) else -1.0

    record = ra.failed_record(solver_name, "ours_adapter", "ours", map_rel, num_agents, seed, wall_ms)
    record.update(
        {
            "solved": 1 if solved else 0,
            "validated": validated,
            "runtime_ms": round(runtime_ms, 3),
            "sum_of_costs": soc if solved else -1,
            "makespan": makespan if solved else -1,
            "lower_bound": lb if lb else -1,
            "suboptimality": round(subopt, 6) if subopt > 0 else -1.0,
        }
    )
    return record


# --------------------------------------------------------------------------------------
# Reference backend: dispatch to run_all's original-repo runners (pibt2 / lacam3 / EECBS)
# --------------------------------------------------------------------------------------
def run_ref(
    solver_key: str,
    solvers_cfg: Dict[str, Any],
    paths_cfg: Dict[str, str],
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
    max_timestep: int,
) -> Optional[Dict[str, Any]]:
    scfg = solvers_cfg[solver_key]
    backend = scfg["backend"]
    approach = scfg["approach"]
    sargs = list(scfg.get("args", []))
    if backend == "pibt2_mapf":
        return ra.run_pibt2_mapf(solver_key, approach, sargs, paths_cfg, map_rel, scen_rel, num_agents, seed, time_limit_sec, max_timestep)
    if backend == "lacam3":
        return ra.run_lacam3(solver_key, approach, sargs, paths_cfg, map_rel, scen_rel, num_agents, seed, time_limit_sec)
    if backend == "eecbs":
        return ra.run_eecbs(solver_key, approach, sargs, paths_cfg, map_rel, scen_rel, num_agents, seed, time_limit_sec)
    raise ValueError(f"Unknown reference backend: {backend}")


# --------------------------------------------------------------------------------------
# Statistics helpers
# --------------------------------------------------------------------------------------
def median_iqr(values: List[float]) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    """Return (median, q1, q3) or (None, None, None) for empty input."""
    if not values:
        return None, None, None
    med = float(statistics.median(values))
    if len(values) < 2:
        return med, med, med
    q1, _, q3 = statistics.quantiles(values, n=4)
    return med, float(q1), float(q3)


def mannwhitney_p(a: List[float], b: List[float]) -> Optional[float]:
    """Two-sided Mann-Whitney U p-value; None if insufficient data; 1.0 for identical arrays."""
    if len(a) < 2 or len(b) < 2:
        return None
    if sorted(a) == sorted(b):
        return 1.0
    return float(sps.mannwhitneyu(a, b, alternative="two-sided").pvalue)


def aggregate(records: List[Dict[str, Any]], keys: Tuple[str, str, int]) -> Dict[str, Any]:
    """Aggregate one solver's records for a (map, scenario, N) configuration."""
    rows = [r for r in records if (r["map"], r["agents"]) == (keys[0], keys[2])]
    solved = [r for r in rows if r["solved"] == 1 and r["validated"]]
    success_rate = 100.0 * len(solved) / len(rows) if rows else 0.0
    med_rt, q1_rt, q3_rt = median_iqr([r["runtime_ms"] for r in solved])
    med_sub, q1_sub, q3_sub = median_iqr([r["suboptimality"] for r in solved if r["suboptimality"] > 0])
    med_mk, _, _ = median_iqr([float(r["makespan"]) for r in solved if r["makespan"] > 0])
    return {
        "runs": len(rows),
        "success_rate_pct": round(success_rate, 2),
        "runtime_ms_median": med_rt,
        "runtime_ms_iqr": None if q1_rt is None else round(q3_rt - q1_rt, 3),
        "suboptimality_median": med_sub,
        "suboptimality_iqr": None if q1_sub is None else round(q3_sub - q1_sub, 3),
        "makespan_median": med_mk,
        "_solved_records": solved,
    }


def compare_config(ours: List[Dict[str, Any]], ref: List[Dict[str, Any]], keys: Tuple[str, str, int]) -> Dict[str, Any]:
    a = aggregate(ours, keys)
    r = aggregate(ref, keys)
    gap = None
    if a["suboptimality_median"] and r["suboptimality_median"]:
        gap = 100.0 * (a["suboptimality_median"] - r["suboptimality_median"]) / r["suboptimality_median"]
    return {
        "map": keys[0],
        "agents": keys[2],
        "ours": {k: v for k, v in a.items() if not k.startswith("_")},
        "reference": {k: v for k, v in r.items() if not k.startswith("_")},
        "optimality_gap_pct": round(gap, 3) if gap is not None else None,
        "p_runtime_mannwhitney": mannwhitney_p([x["runtime_ms"] for x in a["_solved_records"]], [x["runtime_ms"] for x in r["_solved_records"]]),
        "p_suboptimality_mannwhitney": mannwhitney_p(
            [x["suboptimality"] for x in a["_solved_records"] if x["suboptimality"] > 0],
            [x["suboptimality"] for x in r["_solved_records"] if x["suboptimality"] > 0],
        ),
    }


def verdict(cfg_cmp: Dict[str, Any], selfcheck: bool) -> str:
    sr_o, sr_r = cfg_cmp["ours"]["success_rate_pct"], cfg_cmp["reference"]["success_rate_pct"]
    if selfcheck:
        ok = sr_o == sr_r and cfg_cmp["ours"]["runs"] == cfg_cmp["reference"]["runs"]
        if ok and cfg_cmp["ours"]["success_rate_pct"] == 100.0:
            soc_o = [x["sum_of_costs"] for x in []]  # placeholder; deeper check done by caller
        return "PASS" if ok else "FAIL"
    if sr_o == sr_r and sr_r == 100.0:
        return "PASS"
    if abs(sr_o - sr_r) <= 10.0:
        return "WARN"
    return "FAIL"


def fmt(v: Any, nd: int = 3) -> str:
    return "n/a" if v is None else f"{v:.{nd}f}" if isinstance(v, float) else str(v)


def write_report(tag: str, out_dir: Path, meta: Dict[str, Any], configs: List[Dict[str, Any]], cross_reference: bool) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{tag}.json"
    json_path.write_text(json.dumps({**meta, "configs": configs}, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        f"# Comparison report: `{meta['ours']}` vs `{meta['reference']}`",
        "",
        f"- Instances: map `{meta['map']}`, scenario `{meta['scen']}`, time limit {meta['time_limit_sec']}s, seeds {meta['seeds']}",
        f"- Mode: {'SELF-CHECK (ours == reference binary)' if meta['selfcheck'] else ('CROSS-REFERENCE A/B (both sides are config.yaml solvers)' if cross_reference else 'OURS adapter vs reference')}",
        f"- Runs per config: {meta['seeds'].__len__()} (deterministic; trajectory validated independently on both sides)",
        "",
        "| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |",
        "|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|",
    ]
    for c in configs:
        o, r = c["ours"], c["reference"]
        lines.append(
            f"| {c['agents']} | {o['success_rate_pct']} | {r['success_rate_pct']} "
            f"| {fmt(o['runtime_ms_median'])} ± {fmt(o['runtime_ms_iqr'])} "
            f"| {fmt(r['runtime_ms_median'])} ± {fmt(r['runtime_ms_iqr'])} "
            f"| {fmt(o['suboptimality_median'])} ± {fmt(o['suboptimality_iqr'])} "
            f"| {fmt(r['suboptimality_median'])} ± {fmt(r['suboptimality_iqr'])} "
            f"| {fmt(c['optimality_gap_pct'])} | {fmt(c['p_runtime_mannwhitney'])} "
            f"| {fmt(c['p_suboptimality_mannwhitney'])} | {c['verdict']} |"
        )
    md_path = out_dir / f"{tag}.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path


# --------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Compare 'ours' vs original author implementation on matched instances.")
    parser.add_argument("--config", default="benchmarks/config.yaml")
    parser.add_argument("--ref", required=True, help="Reference solver key from config.yaml (external/ original).")
    parser.add_argument("--ours", default=None, help="Solver key from config.yaml => self-check mode (ours == ref).")
    parser.add_argument("--ours-cmd", default=None, help='Adapter command for our own binary, e.g. "src/tv1/build/pibt {instance}".')
    parser.add_argument("--ours-name", default=None, help="Display name for the ours side (default: ours_adapter).")
    parser.add_argument("--map", required=True, help="Map name under data/sample/, e.g. random-32-32-20 (scen auto: <map>-random-1.scen).")
    parser.add_argument("--scen", default=None, help="Explicit scenario path (relative to repo root). Defaults to data/sample/<map>-random-1.scen.")
    parser.add_argument("--ns", required=True, help="Comma-separated agent counts, e.g. 10,30.")
    parser.add_argument("--seeds", default="1,2,3", help="Comma-separated seeds.")
    parser.add_argument("--time-limit", type=int, default=1)
    parser.add_argument("--max-timestep", type=int, default=1000)
    parser.add_argument("--selfcheck", action="store_true", help="Assert ours == reference solutions (only with --ours KEY).")
    parser.add_argument("--tag", default=None, help="Output file tag (default: <ours>_vs_<ref>_<map>).")
    args = parser.parse_args()

    if args.selfcheck and not args.ours:
        parser.error("--selfcheck requires --ours <config solver key>")

    cfg = yaml.safe_load((REPO_ROOT / args.config).read_text(encoding="utf-8"))
    paths_cfg, solvers_cfg = cfg["paths"], cfg["solvers"]

    if args.ours and args.ours not in solvers_cfg and not args.ours_cmd:
        parser.error(f"--ours must be a config.yaml solver key (got '{args.ours}') or use --ours-cmd instead.")

    map_rel = f"data/sample/{args.map}.map"
    scen_rel = args.scen or f"data/sample/{args.map}-random-1.scen"
    if not (REPO_ROOT / map_rel).exists():
        sys.exit(f"[ERROR] map not found: {map_rel}")
    if not (REPO_ROOT / scen_rel).exists():
        sys.exit(f"[ERROR] scenario not found: {scen_rel} (pass --scen explicitly)")

    ns = [int(x) for x in args.ns.split(",")]
    seeds = [int(x) for x in args.seeds.split(",")]

    ours_name = args.ours_name or args.ours or "ours_adapter"
    ref_name = args.ref
    selfcheck = args.selfcheck
    n_seeds = len(seeds)

    print(f"[plan] ours={ours_name!r} ref={ref_name!r} map={args.map} N={ns} seeds={seeds} tlim={args.time_limit}s")

    our_records: List[Dict[str, Any]] = []
    ref_records: List[Dict[str, Any]] = []

    for n in ns:
        for seed in seeds:
            # --- reference (external original) ---
            r_rec = run_ref(ref_name, solvers_cfg, paths_cfg, map_rel, scen_rel, n, seed, args.time_limit, args.max_timestep)
            if r_rec is None:
                sys.exit(f"[ERROR] reference binary for '{ref_name}' is missing (build external/ first).")
            ref_records.append(r_rec)
            print(
                f"[ref ] {ref_name:22s} N={n:<4d} s={seed:<2d} solved={r_rec['solved']} val={r_rec['validated']} "
                f"soc={r_rec['sum_of_costs']:>6} lb={r_rec['lower_bound']:>6} subopt={r_rec['suboptimality']:>8} t={r_rec['runtime_ms']}ms"
            )

            # --- ours ---
            if selfcheck or args.ours in solvers_cfg:
                # ours is itself a reference solver key: cross-reference A/B or self-check
                o_rec = run_ref(args.ours, solvers_cfg, paths_cfg, map_rel, scen_rel, n, seed, args.time_limit, args.max_timestep)
                o_rec = dict(o_rec)
                o_rec["solver"] = ours_name
                o_rec["backend"] = "selfcheck" if selfcheck else "reference"
            else:
                o_rec = run_ours(args.ours_cmd, ours_name, map_rel, scen_rel, n, seed, args.time_limit, args.max_timestep)
            our_records.append(o_rec)
            print(
                f"[ours] {ours_name:22s} N={n:<4d} s={seed:<2d} solved={o_rec['solved']} val={o_rec['validated']} "
                f"soc={o_rec['sum_of_costs']:>6} lb={o_rec['lower_bound']:>6} subopt={o_rec['suboptimality']:>8} t={o_rec['runtime_ms']}ms"
            )

    # --- aggregate & compare per (map, N) ---
    configs = []
    for n in ns:
        keys = (Path(map_rel).name, "", n)
        c = compare_config(our_records, ref_records, keys)
        c["verdict"] = verdict(c, selfcheck)
        if selfcheck:
            # deeper self-check: identical deterministic solutions expected
            o_socs = sorted(x["sum_of_costs"] for x in our_records if x["agents"] == n)
            r_socs = sorted(x["sum_of_costs"] for x in ref_records if x["agents"] == n)
            if c["ours"]["success_rate_pct"] == 100.0 and o_socs != r_socs:
                c["verdict"] = "FAIL (same binary should give identical SoC)"
        configs.append(c)

    overall = "PASS" if all(c["verdict"] == "PASS" for c in configs) else "CHECK"
    meta = {
        "ours": ours_name,
        "reference": ref_name,
        "map": args.map,
        "scen": scen_rel,
        "seeds": seeds,
        "time_limit_sec": args.time_limit,
        "max_timestep": args.max_timestep,
        "selfcheck": selfcheck,
        "overall": overall,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    tag = args.tag or f"{ours_name}_vs_{ref_name}_{args.map}"
    md_path = write_report(tag, REPO_ROOT / "benchmarks" / "results" / "compare", meta, configs, cross_reference=bool(args.ours and args.ours in solvers_cfg and not selfcheck))

    print("\n" + "=" * 100)
    for c in configs:
        o, r = c["ours"], c["reference"]
        print(
            f"[{c['verdict']:>5}] N={c['agents']:<4d} SR: ours {o['success_rate_pct']}% vs ref {r['success_rate_pct']}% | "
            f"time: {fmt(o['runtime_ms_median'])} vs {fmt(r['runtime_ms_median'])} ms | "
            f"SoC/LB: {fmt(o['suboptimality_median'])} vs {fmt(r['suboptimality_median'])} | "
            f"gap={fmt(c['optimality_gap_pct'])}% | p(time)={fmt(c['p_runtime_mannwhitney'])}"
        )
    print(f"OVERALL: {overall}\nReport: {md_path}")


if __name__ == "__main__":
    main()
