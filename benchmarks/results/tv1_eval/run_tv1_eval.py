#!/usr/bin/env python3
"""
Sequential (max_workers=1) comprehensive evaluation suite for tv1 (PIBT + Swap).
Writes all raw records, logs, and CSVs under benchmarks/results/tv1_eval/.

Experiments covered:
  1. Timing & Profiling Anatomy (N=10..1000, init_ms vs runtime_ms vs wall_ms,
     ll_nodes, tv1 steady_clock float ms vs external/pibt2 integer ms,
     DistTableCache hit impact, and --dist-init on/off).
  2. A/B Reference Comparison (30 seeds): tv1_pibt & tv1_pibt_swap_off vs pibt2_pibt
     on random-32-32-10 (N=10,20,40) and random-32-32-20 (N=20,50,100,200).
  3. E2 Swap Ablation (30 seeds): --swap on vs --swap off on random-32-32-20
     (N=20,50,100,200) and room-64-64-8 (N=10,20,40).
  4. E1 Scalability (30 seeds): empty-48-48 & random-64-64-20 at
     N in {100,200,400,600,800,1000} for tv1_pibt, tv1_pibt_swap_off, pibt2_pibt,
     lacam3_lacam_swap, lacam3_lacam_noswap, and eecbs (w=1.2, 1 seed).
  5. E3 Optimality Gap (30 seeds): random-32-32-10 & room-64-64-8 at N in {10,20,40}
     against eecbs_w10 (w=1.0, 1 seed).
"""

import argparse
import csv
import json
import shlex
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
BENCH_DIR = REPO_ROOT / "benchmarks"
EVAL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BENCH_DIR))

import run_all as ra  # noqa: E402
import compare_with_reference as cwr  # noqa: E402


def run_tv1_solver(
    solver_name: str,
    extra_args: List[str],
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
    max_timestep: int,
    exp_tag: str,
) -> Dict[str, Any]:
    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    width, height, blocked = ra.parse_movingai_map(map_abs)
    pairs = ra.parse_movingai_scen(scen_abs, num_agents)

    instance = {
        "map": str(map_abs),
        "width": width,
        "height": height,
        "grid": ["".join("#" if b else "." for b in row) for row in blocked],
        "starts": [[sx, sy] for sx, sy, _, _ in pairs],
        "goals": [[gx, gy] for _, _, gx, gy in pairs],
        "seed": seed,
        "time_limit_sec": time_limit_sec,
        "max_timestep": max_timestep,
    }

    bin_path = REPO_ROOT / "src" / "tv1" / "build" / "pibt"
    with tempfile.TemporaryDirectory() as tmpdir:
        inst_file = Path(tmpdir) / "instance.json"
        inst_file.write_text(json.dumps(instance), encoding="utf-8")
        cmd = [
            str(bin_path),
            str(inst_file),
            "--seed",
            str(seed),
            "--time-limit",
            str(time_limit_sec),
        ] + extra_args
        proc, wall_ms, peak_mb = ra.run_with_peak_mem(cmd, time_limit_sec + 15)

    if proc is None or proc.returncode != 0:
        rec = ra.failed_record(solver_name, "json_command", "1_RuleBased_1Step_own", map_rel, num_agents, seed, wall_ms, peak_mb)
        rec.update({
            "experiment": exp_tag,
            "init_ms": None,
            "total_ms": None,
            "swap_triggers": None,
            "swap_pulls": None,
            "backtracks": None,
            "soc_mismatch": False,
        })
        return rec

    stdout = proc.stdout or ""
    out = json.loads(stdout.strip().splitlines()[-1])

    traj = [[(int(p[0]), int(p[1])) for p in cfg] for cfg in out.get("trajectory", [])]
    starts = [(p[0], p[1]) for p in pairs]
    goals = [(p[2], p[3]) for p in pairs]

    declared_solved = bool(out.get("solved", False))
    if declared_solved:
        validated = bool(traj) and ra.validate_trajectory(map_abs, starts, goals, traj)
    else:
        # Also verify partial trajectory is collision-free (goals=None) and bounded by max_timestep+1
        partial_ok = bool(traj) and len(traj) <= max_timestep + 1 and ra.validate_trajectory(map_abs, starts, None, traj)
        validated = partial_ok  # stored cleanly; solved stays 0

    solved = bool(declared_solved and validated)

    declared_soc = int(out.get("sum_of_costs", -1))
    declared_mk = int(out.get("makespan", -1))
    if solved:
        soc, makespan = ra.recompute_soc_makespan(traj)
        soc_mismatch = (declared_soc != soc) or (declared_mk != makespan)
    else:
        soc = -1
        makespan = -1
        soc_mismatch = (declared_soc != -1) or (declared_mk != -1)

    lb = int(out.get("lower_bound", -1))
    subopt = (soc / lb) if (solved and lb > 0) else -1.0

    init_ms = out.get("init_ms")
    loop_ms = out.get("runtime_ms")
    total_ms = out.get("total_ms")

    return {
        "experiment": exp_tag,
        "solver": solver_name,
        "backend": "json_command",
        "approach": "1_RuleBased_1Step_own",
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved else 0,
        "declared_solved": 1 if declared_solved else 0,
        "validated": validated,
        "soc_mismatch": soc_mismatch,
        "runtime_ms": round(float(loop_ms), 4) if loop_ms is not None else round(wall_ms, 4),
        "init_ms": round(float(init_ms), 4) if init_ms is not None else None,
        "total_ms": round(float(total_ms), 4) if total_ms is not None else None,
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": round(float(loop_ms), 4) if (solved and loop_ms is not None) else -1.0,
        "sum_of_costs": soc,
        "declared_sum_of_costs": declared_soc,
        "makespan": makespan,
        "declared_makespan": declared_mk,
        "lower_bound": lb,
        "suboptimality": round(subopt, 6) if subopt > 0 else -1.0,
        "search_iterations": out.get("search_iterations"),
        "hl_nodes": None,
        "ll_nodes": out.get("ll_nodes"),
        "swap_triggers": out.get("swap_triggers"),
        "swap_pulls": out.get("swap_pulls"),
        "backtracks": out.get("backtracks"),
        "peak_mem_mb": peak_mb,
    }


def run_ext_solver(
    solver_key: str,
    solvers_cfg: Dict[str, Any],
    paths_cfg: Dict[str, str],
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
    max_timestep: int,
    exp_tag: str,
) -> Dict[str, Any]:
    rec = cwr.run_ref(
        solver_key, solvers_cfg, paths_cfg, map_rel, scen_rel,
        num_agents, seed, time_limit_sec, max_timestep
    )
    assert rec is not None, f"External solver {solver_key} missing!"
    rec = dict(rec)
    rec["experiment"] = exp_tag
    rec["declared_solved"] = rec["solved"]
    rec["soc_mismatch"] = False
    rec["init_ms"] = None
    rec["total_ms"] = rec["runtime_ms"]
    rec["swap_triggers"] = None
    rec["swap_pulls"] = None
    rec["backtracks"] = None
    return rec


def run_dist_cache_benchmark() -> Dict[str, Any]:
    """Compare DistTableCache performance across distinct-goal counts on random-64-64-20 N=1000."""
    map_rel = "data/sample/random-64-64-20.map"
    scen_rel = "data/sample/random-64-64-20-random-1.scen"
    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    width, height, blocked = ra.parse_movingai_map(map_abs)
    pairs = ra.parse_movingai_scen(scen_abs, 1000)

    # Also check how many distinct goals exist in each MovingAI .scen up to max N
    scen_goal_stats = {}
    for mp_name, n_max in [
        ("empty-48-48", 1000),
        ("random-64-64-20", 1000),
        ("random-32-32-20", 200),
        ("random-32-32-10", 40),
        ("room-64-64-8", 40),
    ]:
        p = ra.parse_movingai_scen(REPO_ROOT / f"data/sample/{mp_name}-random-1.scen", n_max)
        uniq = len({(x[2], x[3]) for x in p})
        scen_goal_stats[f"{mp_name}_N{n_max}"] = {"agents": n_max, "unique_goals": uniq}

    # Test DistTableCache reuse by replicating goal sets (k distinct goals for N=1000 agents)
    # Note: in one-shot MAPF goals are distinct; in lifelong/warehouse or clustered tasks goals repeat.
    # To isolate init_ms without violating starts/goals collision, run max_timestep=0 (init only)
    # or valid runs with distinct starts and k distinct goals (note tv1 doesn't require distinct goals in DistTable).
    bin_path = REPO_ROOT / "src" / "tv1" / "build" / "pibt"
    cache_results = []
    for k_distinct in [1000, 200, 50, 10, 1]:
        starts = [[sx, sy] for sx, sy, _, _ in pairs]
        goals = [[pairs[i % k_distinct][2], pairs[i % k_distinct][3]] for i in range(1000)]
        inst = {
            "map": str(map_abs),
            "width": width,
            "height": height,
            "grid": ["".join("#" if b else "." for b in row) for row in blocked],
            "starts": starts,
            "goals": goals,
            "seed": 1,
            "time_limit_sec": 10,
            "max_timestep": 0,  # isolate init_ms + DistTable construction
        }
        init_list = []
        rss_list = []
        with tempfile.TemporaryDirectory() as tmpdir:
            inst_file = Path(tmpdir) / "inst.json"
            inst_file.write_text(json.dumps(inst), encoding="utf-8")
            for _ in range(5):
                proc, wall_ms, peak_mb = ra.run_with_peak_mem(
                    [str(bin_path), str(inst_file), "--seed", "1", "--swap", "on"], 20
                )
                out = json.loads(proc.stdout.strip().splitlines()[-1])
                init_list.append(float(out["init_ms"]))
                if peak_mb is not None:
                    rss_list.append(peak_mb)
        cache_results.append({
            "agents": 1000,
            "distinct_goals": k_distinct,
            "init_ms_median": round(sorted(init_list)[len(init_list) // 2], 4),
            "init_ms_all": [round(x, 4) for x in init_list],
            "peak_mem_mb_median": round(sorted(rss_list)[len(rss_list) // 2], 2) if rss_list else None,
        })

    return {
        "scen_goal_stats": scen_goal_stats,
        "dist_cache_N1000_random64": cache_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", action="store_true", help="Skip already recorded (experiment, solver, map, agents, seed)")
    args = parser.parse_args()

    cfg = yaml.safe_load((BENCH_DIR / "config.yaml").read_text(encoding="utf-8"))
    paths_cfg = cfg["paths"]
    solvers_cfg = cfg["solvers"]

    raw_jsonl = EVAL_DIR / "raw_records.jsonl"
    done_keys: Set[Tuple[str, str, str, int, int]] = set()
    records: List[Dict[str, Any]] = []

    if args.resume and raw_jsonl.exists():
        for line in raw_jsonl.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            records.append(r)
            done_keys.add((r["experiment"], r["solver"], r["map"], int(r["agents"]), int(r["seed"])))
        print(f"[resume] Loaded {len(records)} existing records.")
    elif raw_jsonl.exists():
        raw_jsonl.unlink()

    seeds_30 = list(range(1, 31))

    # Build plan of runs: (exp_tag, kind, solver_name, extra_or_key, map_rel, scen_rel, n, seed, tlim, max_ts)
    tasks = []

    # 1. E1 Scalability & Profiling (30 seeds, max_ts=3000, tlim=10)
    for mp in ["empty-48-48", "random-64-64-20"]:
        map_rel = f"data/sample/{mp}.map"
        scen_rel = f"data/sample/{mp}-random-1.scen"
        # Small N for Timing & Profiling Anatomy (N=10..50)
        for n in [10, 20, 40, 50]:
            for s in seeds_30:
                tasks.append(("prof_small", "tv1", "tv1_pibt", ["--swap", "on", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 3000))
                tasks.append(("prof_small", "tv1", "tv1_pibt_swap_off", ["--swap", "off", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 3000))
                tasks.append(("prof_small", "ext", "pibt2_pibt", "pibt2_pibt", map_rel, scen_rel, n, s, 10, 3000))

        # Main E1 N in {100, 200, 400, 600, 800, 1000}
        for n in [100, 200, 400, 600, 800, 1000]:
            for s in seeds_30:
                tasks.append(("exp1", "tv1", "tv1_pibt", ["--swap", "on", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 3000))
                tasks.append(("exp1", "tv1", "tv1_pibt_swap_off", ["--swap", "off", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 3000))
                tasks.append(("exp1", "ext", "pibt2_pibt", "pibt2_pibt", map_rel, scen_rel, n, s, 10, 3000))
                tasks.append(("exp1", "ext", "lacam3_lacam_swap", "lacam3_lacam_swap", map_rel, scen_rel, n, s, 10, 3000))
                tasks.append(("exp1", "ext", "lacam3_lacam_noswap", "lacam3_lacam_noswap", map_rel, scen_rel, n, s, 10, 3000))
            tasks.append(("exp1", "ext", "eecbs", "eecbs", map_rel, scen_rel, n, 1, 10, 3000))

    # 2. E2 Ablation & A/B Reference Comparison (30 seeds, max_ts=2000, tlim=10)
    for n in [20, 50, 100, 200]:
        map_rel = "data/sample/random-32-32-20.map"
        scen_rel = "data/sample/random-32-32-20-random-1.scen"
        for s in seeds_30:
            tasks.append(("exp2", "tv1", "tv1_pibt", ["--swap", "on", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 2000))
            tasks.append(("exp2", "tv1", "tv1_pibt_swap_off", ["--swap", "off", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 2000))
            tasks.append(("exp2", "ext", "pibt2_pibt", "pibt2_pibt", map_rel, scen_rel, n, s, 10, 2000))

    # 3. E3 Optimality Gap & room-64-64-8 E2 Ablation & A/B Reference (30 seeds, max_ts=2000, tlim=10)
    for mp in ["random-32-32-10", "room-64-64-8"]:
        map_rel = f"data/sample/{mp}.map"
        scen_rel = f"data/sample/{mp}-random-1.scen"
        for n in [10, 20, 40]:
            for s in seeds_30:
                tasks.append(("exp3", "tv1", "tv1_pibt", ["--swap", "on", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 2000))
                tasks.append(("exp3", "tv1", "tv1_pibt_swap_off", ["--swap", "off", "--dist-init", "on"], map_rel, scen_rel, n, s, 10, 2000))
                tasks.append(("exp3", "ext", "pibt2_pibt", "pibt2_pibt", map_rel, scen_rel, n, s, 10, 2000))
            tasks.append(("exp3", "ext", "eecbs_w10", "eecbs_w10", map_rel, scen_rel, n, 1, 10, 2000))

    # 4. --dist-init off ablation (30 seeds on representative configs)
    dist_init_configs = [
        ("empty-48-48", [100, 400, 1000], 3000),
        ("random-32-32-10", [10, 20, 40], 2000),
        ("random-32-32-20", [20, 50, 100, 200], 2000),
        ("room-64-64-8", [10, 20, 40], 2000),
    ]
    for mp, ns, mts in dist_init_configs:
        map_rel = f"data/sample/{mp}.map"
        scen_rel = f"data/sample/{mp}-random-1.scen"
        for n in ns:
            for s in seeds_30:
                tasks.append(("dist_init", "tv1", "tv1_pibt_dist_off", ["--swap", "on", "--dist-init", "off"], map_rel, scen_rel, n, s, 10, mts))

    total = len(tasks)
    print(f"[tv1_eval] Planned {total} total sequential runs (already done: {len(done_keys)}).")
    t_start = time.perf_counter()

    with raw_jsonl.open("a", encoding="utf-8") as fout:
        for idx, (exp_tag, kind, solver_name, extra, map_rel, scen_rel, n, s, tlim, mts) in enumerate(tasks, 1):
            key = (exp_tag, solver_name, Path(map_rel).name, n, s)
            if key in done_keys:
                continue
            if kind == "tv1":
                rec = run_tv1_solver(solver_name, extra, map_rel, scen_rel, n, s, tlim, mts, exp_tag)
            else:
                rec = run_ext_solver(extra, solvers_cfg, paths_cfg, map_rel, scen_rel, n, s, tlim, mts, exp_tag)
            records.append(rec)
            done_keys.add(key)
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if idx % 100 == 0 or idx == total or rec["solver"] == "eecbs" or rec["solver"] == "eecbs_w10":
                fout.flush()
                elapsed = time.perf_counter() - t_start
                print(
                    f"[{idx}/{total} | {elapsed:.1f}s] {exp_tag:10s} {solver_name:20s} "
                    f"{Path(map_rel).stem:16s} N={n:<4d} s={s:<2d} "
                    f"solved={rec['solved']} val={rec['validated']} "
                    f"t={rec['runtime_ms']}ms rss={rec['peak_mem_mb']}MB",
                    flush=True,
                )

    # Write flat CSV
    csv_path = EVAL_DIR / "summary_all.csv"
    fieldnames = [
        "experiment", "solver", "backend", "approach", "map", "agents", "seed",
        "solved", "declared_solved", "validated", "soc_mismatch",
        "runtime_ms", "init_ms", "total_ms", "wall_ms", "initial_runtime_ms",
        "sum_of_costs", "declared_sum_of_costs", "makespan", "declared_makespan",
        "lower_bound", "suboptimality", "search_iterations", "hl_nodes", "ll_nodes",
        "swap_triggers", "swap_pulls", "backtracks", "peak_mem_mb",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as cf:
        w = csv.DictWriter(cf, fieldnames=fieldnames)
        w.writeheader()
        for r in records:
            w.writerow({k: r.get(k) for k in fieldnames})

    # DistTableCache micro-benchmark
    cache_bench = run_dist_cache_benchmark()
    (EVAL_DIR / "dist_cache_bench.json").write_text(
        json.dumps(cache_bench, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"[tv1_eval] Complete! {len(records)} records saved to {csv_path} in {time.perf_counter()-t_start:.1f}s")


if __name__ == "__main__":
    main()
