#!/usr/bin/env python3
"""
Statistical & Quantitative Analyzer for tv1_eval (PIBT + Swap).
Reads benchmarks/results/tv1_eval/raw_records.jsonl and dist_cache_bench.json,
computes all METRICS.md metrics (Median +/- IQR, two-sided Mann-Whitney U alpha=0.05,
log-log alpha & R^2 for both loop-only runtime_ms and total_ms=init+runtime,
optimality gaps, Peak RSS, 0ms truncation counts), and outputs:
  - benchmarks/results/tv1_eval/eval_tables.json
  - benchmarks/results/tv1_eval/eval_report.md
"""

import json
import math
import platform
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats as sps

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[2]

MAP_FREE_CELLS = {
    "empty-48-48.map": 2304,
    "random-64-64-20.map": 3270,
    "random-32-32-20.map": 819,
    "random-32-32-10.map": 922,
    "room-64-64-8.map": 3232,
}


def hardware_info() -> Dict[str, str]:
    cpu = "unknown"
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    ram_gb = "unknown"
    try:
        m = re.search(r"MemTotal:\s+(\d+) kB", Path("/proc/meminfo").read_text(encoding="utf-8"))
        if m:
            ram_gb = f"{int(m.group(1)) / (1024**2):.1f} GB"
    except OSError:
        pass
    return {"cpu": cpu, "ram": ram_gb, "os": platform.platform()}


def med_iqr(vals: List[float]) -> Tuple[Optional[float], Optional[float], Optional[float], Optional[float]]:
    if not vals:
        return None, None, None, None
    arr = np.asarray(vals, dtype=float)
    med = float(np.median(arr))
    q25, q75 = np.percentile(arr, [25, 75])
    return med, float(q75 - q25), float(q25), float(q75)


def mwu_p(a: List[float], b: List[float]) -> Optional[float]:
    if len(a) < 2 or len(b) < 2:
        return None
    if sorted(a) == sorted(b):
        return 1.0
    return float(sps.mannwhitneyu(a, b, alternative="two-sided").pvalue)


def fmt_mi(med: Optional[float], iqr: Optional[float], dec: int = 3) -> str:
    if med is None:
        return "-"
    return f"{med:.{dec}f} ± {iqr:.{dec}f}"


def fmt_p(p: Optional[float]) -> str:
    if p is None:
        return "n/a"
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


def loglog_fit(ns: List[int], ts: List[float], floor_ms: Optional[float] = 0.5) -> Dict[str, Any]:
    if len(ns) < 2:
        return {"alpha": None, "r2": None, "n_points": len(ns)}
    x = np.log10(np.asarray(ns, dtype=float))
    t_arr = np.asarray(ts, dtype=float)
    if floor_ms is not None:
        t_arr = np.maximum(t_arr, floor_ms)
    else:
        t_arr = np.maximum(t_arr, 1e-6)
    y = np.log10(t_arr)
    slope, intercept = np.polyfit(x, y, 1)
    y_pred = slope * x + intercept
    ss_res = float(np.sum((y - y_pred) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
    return {"alpha": round(float(slope), 4), "r2": round(float(r2), 4), "n_points": len(ns)}


def summarize_group(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    total = len(rows)
    solved_rows = [r for r in rows if r["solved"] == 1 and r["validated"]]
    unsolved_rows = [r for r in rows if r["solved"] == 0]
    sr = 100.0 * len(solved_rows) / total if total else 0.0

    rt_m, rt_i, _, _ = med_iqr([float(r["runtime_ms"]) for r in solved_rows])
    init_m, init_i, _, _ = med_iqr([float(r["init_ms"]) for r in solved_rows if r.get("init_ms") is not None])
    tot_m, tot_i, _, _ = med_iqr([float(r["total_ms"]) for r in solved_rows if r.get("total_ms") is not None])
    wall_m, wall_i, _, _ = med_iqr([float(r["wall_ms"]) for r in solved_rows])

    # Include all runs for init_ms & peak_mem_mb diagnostics too
    init_all_m, init_all_i, _, _ = med_iqr([float(r["init_ms"]) for r in rows if r.get("init_ms") is not None])
    rss_m, rss_i, _, _ = med_iqr([float(r["peak_mem_mb"]) for r in rows if r.get("peak_mem_mb") is not None])
    rss_sol_m, rss_sol_i, _, _ = med_iqr([float(r["peak_mem_mb"]) for r in solved_rows if r.get("peak_mem_mb") is not None])

    soc_m, soc_i, _, _ = med_iqr([float(r["sum_of_costs"]) for r in solved_rows])
    sub_m, sub_i, _, _ = med_iqr([float(r["suboptimality"]) for r in solved_rows if r.get("suboptimality", -1) > 0])
    mk_m, mk_i, _, _ = med_iqr([float(r["makespan"]) for r in solved_rows])
    ll_m, ll_i, _, _ = med_iqr([float(r["ll_nodes"]) for r in solved_rows if r.get("ll_nodes") is not None])
    bt_m, bt_i, _, _ = med_iqr([float(r["backtracks"]) for r in solved_rows if r.get("backtracks") is not None])
    st_m, st_i, _, _ = med_iqr([float(r["swap_triggers"]) for r in solved_rows if r.get("swap_triggers") is not None])
    sp_m, sp_i, _, _ = med_iqr([float(r["swap_pulls"]) for r in solved_rows if r.get("swap_pulls") is not None])

    st_all_m, st_all_i, _, _ = med_iqr([float(r["swap_triggers"]) for r in rows if r.get("swap_triggers") is not None])
    sp_all_m, sp_all_i, _, _ = med_iqr([float(r["swap_pulls"]) for r in rows if r.get("swap_pulls") is not None])
    bt_all_m, bt_all_i, _, _ = med_iqr([float(r["backtracks"]) for r in rows if r.get("backtracks") is not None])
    rt_un_m, rt_un_i, _, _ = med_iqr([float(r["runtime_ms"]) for r in unsolved_rows])

    zero_ms_count = sum(1 for r in solved_rows if float(r["runtime_ms"]) == 0.0)
    lb_vals = [int(r["lower_bound"]) for r in rows if r.get("lower_bound", -1) > 0]

    return {
        "runs": total,
        "solved": len(solved_rows),
        "sr_pct": round(sr, 2),
        "lower_bound": lb_vals[0] if lb_vals else None,
        "runtime_ms_med": rt_m, "runtime_ms_iqr": rt_i,
        "init_ms_med": init_m, "init_ms_iqr": init_i,
        "init_ms_all_med": init_all_m, "init_ms_all_iqr": init_all_i,
        "total_ms_med": tot_m, "total_ms_iqr": tot_i,
        "wall_ms_med": wall_m, "wall_ms_iqr": wall_i,
        "unsolved_runtime_ms_med": rt_un_m, "unsolved_runtime_ms_iqr": rt_un_i,
        "soc_med": soc_m, "soc_iqr": soc_i,
        "subopt_med": sub_m, "subopt_iqr": sub_i,
        "makespan_med": mk_m, "makespan_iqr": mk_i,
        "ll_nodes_med": ll_m, "ll_nodes_iqr": ll_i,
        "backtracks_med": bt_m, "backtracks_iqr": bt_i,
        "backtracks_all_med": bt_all_m,
        "swap_triggers_med": st_m, "swap_triggers_iqr": st_i,
        "swap_pulls_med": sp_m, "swap_pulls_iqr": sp_i,
        "swap_triggers_all_med": st_all_m,
        "swap_pulls_all_med": sp_all_m,
        "peak_mem_mb_med": rss_m, "peak_mem_mb_iqr": rss_i,
        "peak_mem_mb_solved_med": rss_sol_m,
        "zero_ms_count": zero_ms_count,
    }


def main() -> None:
    raw_jsonl = EVAL_DIR / "raw_records.jsonl"
    records = [json.loads(line) for line in raw_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    dist_cache = json.loads((EVAL_DIR / "dist_cache_bench.json").read_text(encoding="utf-8"))

    # Integrity checks
    solved_all = [r for r in records if r["solved"] == 1]
    unvalidated_solved = [r for r in solved_all if not r["validated"]]
    tv1_records = [r for r in records if r["solver"].startswith("tv1_")]
    soc_mismatches = [r for r in tv1_records if r.get("soc_mismatch")]
    tv1_unsolved_invalid = [r for r in tv1_records if r["solved"] == 0 and not r["validated"]]

    integrity = {
        "total_records": len(records),
        "solved_records": len(solved_all),
        "unvalidated_solved_count": len(unvalidated_solved),
        "tv1_records": len(tv1_records),
        "tv1_soc_mismatch_count": len(soc_mismatches),
        "tv1_unsolved_invalid_partial_count": len(tv1_unsolved_invalid),
    }

    # Index by (experiment, map, agents, solver)
    grouped: Dict[Tuple[str, str, int, str], List[Dict[str, Any]]] = defaultdict(list)
    for r in records:
        grouped[(r["experiment"], r["map"], int(r["agents"]), r["solver"])].append(r)

    # Also build combined E1 + prof_small view for profiling N=10..1000
    prof_grouped: Dict[Tuple[str, int, str], List[Dict[str, Any]]] = defaultdict(list)
    for r in records:
        if r["experiment"] in ("prof_small", "exp1"):
            prof_grouped[(r["map"], int(r["agents"]), r["solver"])].append(r)

    lines: List[str] = []
    lines.append("# TV1 Evaluation Report (`tv1_eval`)")
    lines.append("")
    hw = hardware_info()
    lines.append(f"- Hardware: CPU `{hw['cpu']}`, RAM `{hw['ram']}`, OS `{hw['os']}`")
    lines.append(f"- Integrity: `{integrity}`")
    lines.append("")

    # 1. Profiling Anatomy (N=10..1000)
    lines.append("## 1. Timing & Profiling Anatomy (N=10..1000)")
    lines.append("")
    lines.append("| Map | N | rho (%) | Solver | SR% | init_ms | runtime_ms (loop) | total_ms | wall_ms | init% | ll_nodes | 0ms_cnt | RSS (MB) |")
    lines.append("|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    prof_table = []
    for mp in ["empty-48-48.map", "random-64-64-20.map"]:
        vfree = MAP_FREE_CELLS[mp]
        for n in [10, 20, 40, 50, 100, 200, 400, 600, 800, 1000]:
            rho = 100.0 * n / vfree
            for sol in ["tv1_pibt", "tv1_pibt_swap_off", "pibt2_pibt"]:
                rows = prof_grouped.get((mp, n, sol), [])
                if not rows:
                    continue
                s = summarize_group(rows)
                init_pct = (100.0 * s["init_ms_med"] / s["total_ms_med"]) if (s["init_ms_med"] is not None and s["total_ms_med"]) else None
                lines.append(
                    f"| {mp} | {n} | {rho:.2f} | `{sol}` | {s['sr_pct']:.1f} | "
                    f"{fmt_mi(s['init_ms_med'], s['init_ms_iqr'])} | "
                    f"{fmt_mi(s['runtime_ms_med'], s['runtime_ms_iqr'])} | "
                    f"{fmt_mi(s['total_ms_med'], s['total_ms_iqr'])} | "
                    f"{fmt_mi(s['wall_ms_med'], s['wall_ms_iqr'], 2)} | "
                    f"{f'{init_pct:.1f}%' if init_pct is not None else '-'} | "
                    f"{fmt_mi(s['ll_nodes_med'], s['ll_nodes_iqr'], 0)} | "
                    f"{s['zero_ms_count']}/{s['solved']} | "
                    f"{fmt_mi(s['peak_mem_mb_med'], s['peak_mem_mb_iqr'], 2)} |"
                )
                prof_table.append({"map": mp, "agents": n, "rho_pct": round(rho, 2), "solver": sol, **s})

    lines.append("")
    lines.append("### 1.1 DistTableCache Benchmark (`random-64-64-20`, N=1000)")
    lines.append("```json")
    lines.append(json.dumps(dist_cache, indent=2))
    lines.append("```")
    lines.append("")

    # 1.2 --dist-init on vs off
    lines.append("### 1.2 `--dist-init on` vs `--dist-init off` (30 seeds)")
    lines.append("")
    lines.append("| Map | N | Mode | SR% | runtime_ms | SoC/LB | Makespan | p(SoC/LB) | p(time) |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|")
    dist_init_table = []
    for mp, ns, exp_base in [
        ("empty-48-48.map", [100, 400, 1000], "exp1"),
        ("random-32-32-10.map", [10, 20, 40], "exp3"),
        ("random-32-32-20.map", [20, 50, 100, 200], "exp2"),
        ("room-64-64-8.map", [10, 20, 40], "exp3"),
    ]:
        for n in ns:
            r_on = grouped.get((exp_base, mp, n, "tv1_pibt"), [])
            r_off = grouped.get(("dist_init", mp, n, "tv1_pibt_dist_off"), [])
            s_on = summarize_group(r_on)
            s_off = summarize_group(r_off)
            sol_on = [r for r in r_on if r["solved"] == 1 and r["validated"]]
            sol_off = [r for r in r_off if r["solved"] == 1 and r["validated"]]
            p_sub = mwu_p([float(r["suboptimality"]) for r in sol_on], [float(r["suboptimality"]) for r in sol_off])
            p_rt = mwu_p([float(r["runtime_ms"]) for r in sol_on], [float(r["runtime_ms"]) for r in sol_off])
            lines.append(
                f"| {mp} | {n} | `on` | {s_on['sr_pct']:.1f} | {fmt_mi(s_on['runtime_ms_med'], s_on['runtime_ms_iqr'])} | "
                f"{fmt_mi(s_on['subopt_med'], s_on['subopt_iqr'])} | {fmt_mi(s_on['makespan_med'], s_on['makespan_iqr'], 1)} | {fmt_p(p_sub)} | {fmt_p(p_rt)} |"
            )
            lines.append(
                f"| {mp} | {n} | `off` | {s_off['sr_pct']:.1f} | {fmt_mi(s_off['runtime_ms_med'], s_off['runtime_ms_iqr'])} | "
                f"{fmt_mi(s_off['subopt_med'], s_off['subopt_iqr'])} | {fmt_mi(s_off['makespan_med'], s_off['makespan_iqr'], 1)} | - | - |"
            )
            dist_init_table.append({"map": mp, "agents": n, "on": s_on, "off": s_off, "p_subopt": p_sub, "p_runtime": p_rt})

    # 2. A/B Reference Comparison vs pibt2_pibt (30 seeds)
    lines.append("")
    lines.append("## 2. A/B Reference Comparison (`tv1_pibt_swap_off` & `tv1_pibt` vs `pibt2_pibt`, 30 seeds)")
    lines.append("")
    lines.append("| Map | N | Ours | SR (Ours / Ref) | Ours loop ms | Ours total ms | Ref ms (0ms cnt) | Ours SoC/LB | Ref SoC/LB | Gap% vs Ref | p(SoC) | p(total_ms) |")
    lines.append("|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    ab_table = []
    ab_configs = [
        ("exp3", "random-32-32-10.map", [10, 20, 40]),
        ("exp2", "random-32-32-20.map", [20, 50, 100, 200]),
        ("exp3", "room-64-64-8.map", [10, 20, 40]),
    ]
    for exp_tag, mp, ns in ab_configs:
        for n in ns:
            r_ref = grouped[(exp_tag, mp, n, "pibt2_pibt")]
            s_ref = summarize_group(r_ref)
            sol_ref = [r for r in r_ref if r["solved"] == 1 and r["validated"]]
            for sol in ["tv1_pibt_swap_off", "tv1_pibt"]:
                r_our = grouped[(exp_tag, mp, n, sol)]
                s_our = summarize_group(r_our)
                sol_our = [r for r in r_our if r["solved"] == 1 and r["validated"]]
                gap = None
                if s_our["subopt_med"] and s_ref["subopt_med"]:
                    gap = 100.0 * (s_our["subopt_med"] - s_ref["subopt_med"]) / s_ref["subopt_med"]
                p_soc = mwu_p([float(r["suboptimality"]) for r in sol_our], [float(r["suboptimality"]) for r in sol_ref])
                p_tot = mwu_p([float(r["total_ms"]) for r in sol_our], [float(r["runtime_ms"]) for r in sol_ref])
                lines.append(
                    f"| {mp} | {n} | `{sol}` | {s_our['sr_pct']:.1f}% / {s_ref['sr_pct']:.1f}% | "
                    f"{fmt_mi(s_our['runtime_ms_med'], s_our['runtime_ms_iqr'])} | "
                    f"{fmt_mi(s_our['total_ms_med'], s_our['total_ms_iqr'])} | "
                    f"{fmt_mi(s_ref['runtime_ms_med'], s_ref['runtime_ms_iqr'])} ({s_ref['zero_ms_count']}/{s_ref['solved']}) | "
                    f"{fmt_mi(s_our['subopt_med'], s_our['subopt_iqr'])} | "
                    f"{fmt_mi(s_ref['subopt_med'], s_ref['subopt_iqr'])} | "
                    f"{f'{gap:+.2f}%' if gap is not None else '-'} | {fmt_p(p_soc)} | {fmt_p(p_tot)} |"
                )
                ab_table.append({
                    "map": mp, "agents": n, "ours": sol, "s_our": s_our, "s_ref": s_ref,
                    "gap_pct": gap, "p_soc": p_soc, "p_total_ms": p_tot,
                })

    # 3. E2 Ablation (--swap on vs --swap off, 30 seeds)
    lines.append("")
    lines.append("## 3. E2 Swap Ablation (`--swap on` vs `--swap off`, 30 seeds, Mann-Whitney U two-sided)")
    lines.append("")
    lines.append("| Map | N | rho% | SR (on / off) | SoC/LB (on) | SoC/LB (off) | p(SoC/LB) | Mk (on) | Mk (off) | p(Mk) | triggers (all med) | pulls (all med) |")
    lines.append("|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    e2_table = []
    for exp_tag, mp, ns in [("exp2", "random-32-32-20.map", [20, 50, 100, 200]), ("exp3", "room-64-64-8.map", [10, 20, 40])]:
        vfree = MAP_FREE_CELLS[mp]
        for n in ns:
            r_on = grouped[(exp_tag, mp, n, "tv1_pibt")]
            r_off = grouped[(exp_tag, mp, n, "tv1_pibt_swap_off")]
            s_on = summarize_group(r_on)
            s_off = summarize_group(r_off)
            sol_on = [r for r in r_on if r["solved"] == 1 and r["validated"]]
            sol_off = [r for r in r_off if r["solved"] == 1 and r["validated"]]
            p_sub = mwu_p([float(r["suboptimality"]) for r in sol_on], [float(r["suboptimality"]) for r in sol_off])
            p_mk = mwu_p([float(r["makespan"]) for r in sol_on], [float(r["makespan"]) for r in sol_off])
            p_rt = mwu_p([float(r["runtime_ms"]) for r in sol_on], [float(r["runtime_ms"]) for r in sol_off])
            lines.append(
                f"| {mp} | {n} | {100.0*n/vfree:.2f} | {s_on['sr_pct']:.1f}% / {s_off['sr_pct']:.1f}% | "
                f"{fmt_mi(s_on['subopt_med'], s_on['subopt_iqr'])} | {fmt_mi(s_off['subopt_med'], s_off['subopt_iqr'])} | {fmt_p(p_sub)} | "
                f"{fmt_mi(s_on['makespan_med'], s_on['makespan_iqr'], 1)} | {fmt_mi(s_off['makespan_med'], s_off['makespan_iqr'], 1)} | {fmt_p(p_mk)} | "
                f"{s_on['swap_triggers_all_med']:.1f} | {s_on['swap_pulls_all_med']:.1f} |"
            )
            e2_table.append({
                "map": mp, "agents": n, "rho_pct": round(100.0*n/vfree, 2),
                "on": s_on, "off": s_off, "p_subopt": p_sub, "p_makespan": p_mk, "p_runtime": p_rt,
            })

    # 4. E1 Scalability (30 seeds, N=100..1000)
    lines.append("")
    lines.append("## 4. E1 Scalability (`empty-48-48` & `random-64-64-20`, N=100..1000)")
    lines.append("")
    lines.append("| Map | N | rho% | Solver | SR% | loop_ms | total_ms | SoC/LB | Gap% vs EECBS | Makespan | Peak RSS (MB) |")
    lines.append("|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|")
    e1_table = []
    e1_solvers = ["tv1_pibt", "tv1_pibt_swap_off", "pibt2_pibt", "lacam3_lacam_swap", "lacam3_lacam_noswap", "eecbs"]
    for mp in ["empty-48-48.map", "random-64-64-20.map"]:
        vfree = MAP_FREE_CELLS[mp]
        for n in [100, 200, 400, 600, 800, 1000]:
            s_eecbs = summarize_group(grouped[("exp1", mp, n, "eecbs")])
            for sol in e1_solvers:
                s = summarize_group(grouped[("exp1", mp, n, sol)])
                gap_eecbs = None
                if s["subopt_med"] and s_eecbs["subopt_med"]:
                    gap_eecbs = 100.0 * (s["subopt_med"] - s_eecbs["subopt_med"]) / s_eecbs["subopt_med"]
                lines.append(
                    f"| {mp} | {n} | {100.0*n/vfree:.2f} | `{sol}` | {s['sr_pct']:.1f} | "
                    f"{fmt_mi(s['runtime_ms_med'], s['runtime_ms_iqr'])} | "
                    f"{fmt_mi(s['total_ms_med'], s['total_ms_iqr'])} | "
                    f"{fmt_mi(s['subopt_med'], s['subopt_iqr'])} | "
                    f"{f'{gap_eecbs:+.2f}%' if gap_eecbs is not None else '-'} | "
                    f"{fmt_mi(s['makespan_med'], s['makespan_iqr'], 1)} | "
                    f"{fmt_mi(s['peak_mem_mb_med'], s['peak_mem_mb_iqr'], 2)} |"
                )
                e1_table.append({"map": mp, "agents": n, "rho_pct": round(100.0*n/vfree, 2), "solver": sol, "gap_eecbs_pct": gap_eecbs, **s})

    # Log-log regressions for E1 (N=100..1000) and Profiling (N=10..1000)
    lines.append("")
    lines.append("### 4.1 Log-Log Scaling Exponents (`T proportional to N^alpha`)")
    lines.append("")
    lines.append("| Scope | Map | Solver | Metric | Floor | alpha | R^2 | n_pts |")
    lines.append("|---|---|---|---|---|---:|---:|---:|")
    loglog_rows = []
    for scope_name, ns_list, src_dict in [
        ("E1 (N=100..1000)", [100, 200, 400, 600, 800, 1000], grouped),
        ("Full (N=10..1000)", [10, 20, 40, 50, 100, 200, 400, 600, 800, 1000], prof_grouped),
    ]:
        sol_list = e1_solvers if scope_name.startswith("E1") else ["tv1_pibt", "tv1_pibt_swap_off", "pibt2_pibt"]
        for mp in ["empty-48-48.map", "random-64-64-20.map"]:
            for sol in sol_list:
                metrics_to_fit = [("runtime_ms", "loop_ms")]
                if sol.startswith("tv1_"):
                    metrics_to_fit.append(("total_ms", "init_ms + loop_ms"))
                    metrics_to_fit.append(("init_ms", "init_ms (BFS)"))
                for key_field, label in metrics_to_fit:
                    pts_n, pts_t = [], []
                    for n in ns_list:
                        rows = src_dict.get(("exp1", mp, n, sol) if scope_name.startswith("E1") else (mp, n, sol), [])
                        s = summarize_group(rows)
                        val = s.get(f"{key_field}_med")
                        if val is not None and s["solved"] > 0:
                            pts_n.append(n)
                            pts_t.append(val)
                    for fl_label, fl_val in [("0.5ms floor (METRICS.md)", 0.5), ("unfloored float ms", None)]:
                        if not sol.startswith("tv1_") and fl_val is None:
                            continue
                        fit = loglog_fit(pts_n, pts_t, floor_ms=fl_val)
                        if fit["alpha"] is not None:
                            lines.append(
                                f"| {scope_name} | {mp} | `{sol}` | {label} | {fl_label} | "
                                f"{fit['alpha']:.4f} | {fit['r2']:.4f} | {fit['n_points']} |"
                            )
                            loglog_rows.append({
                                "scope": scope_name, "map": mp, "solver": sol, "metric": label,
                                "floor": fl_label, **fit
                            })

    # 5. E3 Optimality Gap vs EECBS w=1.0
    lines.append("")
    lines.append("## 5. E3 Optimality Gap (`random-32-32-10` & `room-64-64-8`, N=10,20,40 vs `eecbs_w10`)")
    lines.append("")
    lines.append("| Map | N | Solver | SR% | runtime_ms | total_ms | SoC | LB | SoC/LB | Gap% vs EECBS w=1.0 | Makespan | RSS (MB) |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    e3_table = []
    for mp in ["random-32-32-10.map", "room-64-64-8.map"]:
        for n in [10, 20, 40]:
            s_ref = summarize_group(grouped[("exp3", mp, n, "eecbs_w10")])
            for sol in ["tv1_pibt", "tv1_pibt_swap_off", "pibt2_pibt", "eecbs_w10"]:
                s = summarize_group(grouped[("exp3", mp, n, sol)])
                gap = None
                if s["soc_med"] and s_ref["soc_med"]:
                    gap = 100.0 * (s["soc_med"] - s_ref["soc_med"]) / s_ref["soc_med"]
                lines.append(
                    f"| {mp} | {n} | `{sol}` | {s['sr_pct']:.1f} | "
                    f"{fmt_mi(s['runtime_ms_med'], s['runtime_ms_iqr'])} | "
                    f"{fmt_mi(s['total_ms_med'], s['total_ms_iqr'])} | "
                    f"{fmt_mi(s['soc_med'], s['soc_iqr'], 1)} | "
                    f"{s['lower_bound'] or '-'} | "
                    f"{fmt_mi(s['subopt_med'], s['subopt_iqr'])} | "
                    f"{f'{gap:+.2f}%' if gap is not None else '-'} | "
                    f"{fmt_mi(s['makespan_med'], s['makespan_iqr'], 1)} | "
                    f"{fmt_mi(s['peak_mem_mb_med'], s['peak_mem_mb_iqr'], 2)} |"
                )
                e3_table.append({"map": mp, "agents": n, "solver": sol, "gap_eecbs_w10_pct": gap, **s})

    out_md = EVAL_DIR / "eval_report.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    out_json = EVAL_DIR / "eval_tables.json"
    out_json.write_text(json.dumps({
        "hardware": hw,
        "integrity": integrity,
        "dist_cache": dist_cache,
        "profiling": prof_table,
        "dist_init": dist_init_table,
        "ab_reference": ab_table,
        "e2_ablation": e2_table,
        "e1_scalability": e1_table,
        "loglog": loglog_rows,
        "e3_gap": e3_table,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out_md} and {out_json}")


if __name__ == "__main__":
    main()
