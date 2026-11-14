#!/usr/bin/env python3
"""
Analyze Topic 10 MAPF benchmark results & generate mandatory tables + clean plots.

Everything experiment-specific (titles, time limits, statistical comparisons,
gap reference, anytime panels) is read from benchmarks/config.yaml — nothing is
hardcoded here, so the group can change the design by editing config only.

Reads  benchmarks/results/raw/*.json (written by run_all.py)
Writes benchmarks/results/report_metrics.md and PNG figures in
       benchmarks/results/plots/ (grouped per experiment × map).
"""

import argparse
import json
import math
import platform
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent

# ----------------------------- solver styling --------------------------------

SOLVER_STYLE: Dict[str, Dict[str, Any]] = {
    # Own solvers (src/tvX_*)
    "tv1_pibt": {"label": "PIBT own (+swap)", "color": "#9467bd", "marker": "v", "linestyle": "-", "sr_offset": 0.0, "zorder": 5},
    "tv1_pibt_swap_off": {"label": "PIBT own (no-swap)", "color": "#c5b0d5", "marker": "v", "linestyle": "--", "sr_offset": 0.0, "zorder": 4},
    "tv2_lacam": {"label": "LaCAM own", "color": "#1f77b4", "marker": "o", "linestyle": "-", "sr_offset": 0.0, "zorder": 5},
    "tv3_lifelong": {"label": "PIBT-MAPD own", "color": "#1f77b4", "marker": "D", "linestyle": "-", "sr_offset": 0.0, "zorder": 4},
    # External references
    "pibt2_pibt": {"label": "PIBT (ext, no-swap)", "color": "#8c564b", "marker": "v", "linestyle": ":", "sr_offset": 0.0, "zorder": 3},
    "lacam3_lacam_noswap": {"label": "LaCAM (ext, no-swap)", "color": "#aec7e8", "marker": "o", "linestyle": ":", "sr_offset": -0.8, "zorder": 3},
    "lacam3_lacam_swap": {"label": "LaCAM (ext, swap)", "color": "#ff7f0e", "marker": "s", "linestyle": ":", "sr_offset": 0.0, "zorder": 3},
    "lacam3_lacam_star_t10": {"label": "LaCAM* ext (10 s)", "color": "#2ca02c", "marker": "D", "linestyle": "-", "sr_offset": 0.8, "zorder": 6},
    "lacam3_lacam_star_t1": {"label": "LaCAM* ext (1 s)", "color": "#98df8a", "marker": "D", "linestyle": "--", "sr_offset": 1.6, "zorder": 5},
    "lacam3_lacam_star": {"label": "LaCAM* (ext)", "color": "#2ca02c", "marker": "D", "linestyle": "-", "sr_offset": 0.8, "zorder": 6},
    "eecbs": {"label": "EECBS (w=1.2)", "color": "#d62728", "marker": "^", "linestyle": "-.", "sr_offset": 1.6, "zorder": 7},
    "eecbs_w10": {"label": "EECBS (w=1.0)", "color": "#e377c2", "marker": "^", "linestyle": "-.", "sr_offset": 1.6, "zorder": 7},
    "pibt2_mapd_pibt": {"label": "PIBT-MAPD (ext)", "color": "#1f77b4", "marker": "D", "linestyle": ":", "sr_offset": 0.0, "zorder": 3},
    "pibt2_mapd_tp": {"label": "Token Passing (ext)", "color": "#ff7f0e", "marker": "o", "linestyle": "--", "sr_offset": 0.0, "zorder": 3},
}

SOLVER_ORDER = [
    "tv1_pibt",
    "tv1_pibt_swap_off",
    "tv2_lacam",
    "lacam3_lacam_noswap",
    "lacam3_lacam_swap",
    "lacam3_lacam_star_t10",
    "lacam3_lacam_star_t1",
    "lacam3_lacam_star",
    "pibt2_pibt",
    "eecbs_w10",
    "eecbs",
]

LIFELONG_ORDER = ["tv3_lifelong", "pibt2_mapd_pibt", "pibt2_mapd_tp"]

METRIC_LABELS = {
    "sum_of_costs": "SoC",
    "makespan": "makespan",
    "runtime_ms": "runtime (ms)",
    "throughput": "throughput (tasks/step)",
    "service_time": "service time (steps/task)",
}


def solver_meta(solver: str) -> Dict[str, Any]:
    return SOLVER_STYLE.get(
        solver,
        {"label": solver, "color": None, "marker": "o", "linestyle": "-", "sr_offset": 0.0, "zorder": 2},
    )


def _ordered_solvers(present: Any, preferred: List[str]) -> List[str]:
    present_set = set(present)
    ordered = [s for s in preferred if s in present_set]
    extras = sorted(s for s in present_set if s not in ordered)
    return ordered + extras


# ----------------------------- statistics helpers ----------------------------

def median_iqr(values: pd.Series) -> Tuple[float, float]:
    clean = values.dropna()
    if len(clean) == 0:
        return float("nan"), float("nan")
    med = float(np.median(clean))
    q25, q75 = np.percentile(clean, [25, 75])
    return med, float(q75 - q25)


def mann_whitney_u_pvalue(x: np.ndarray, y: np.ndarray) -> Optional[float]:
    """Two-sided Mann-Whitney U p-value (scipy if available, else numpy tie-corrected normal approx)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x = x[~np.isnan(x)]
    y = y[~np.isnan(y)]
    if len(x) < 2 or len(y) < 2:
        return None
    try:
        from scipy.stats import mannwhitneyu  # type: ignore

        _, p = mannwhitneyu(x, y, alternative="two-sided")
        return float(p)
    except ImportError:
        n1, n2 = len(x), len(y)
        n = n1 + n2
        combined = np.concatenate([x, y])
        order = np.argsort(combined, kind="mergesort")
        sorted_vals = combined[order]
        ranks = np.empty(n, dtype=float)
        tie_term = 0.0
        i = 0
        while i < n:
            j = i + 1
            while j < n and sorted_vals[j] == sorted_vals[i]:
                j += 1
            avg_rank = 0.5 * ((i + 1) + j)
            ranks[order[i:j]] = avg_rank
            t = j - i
            if t > 1:
                tie_term += t**3 - t
            i = j
        r1 = float(np.sum(ranks[:n1]))
        u1 = r1 - n1 * (n1 + 1) / 2.0
        mean_u = n1 * n2 / 2.0
        var_u = (n1 * n2 / 12.0) * ((n + 1.0) - tie_term / (n * (n - 1.0))) if n > 1 else 0.0
        if var_u <= 0:
            return 1.0
        z = (abs(u1 - mean_u) - 0.5) / math.sqrt(var_u)
        z = max(0.0, z)
        p = math.erfc(z / math.sqrt(2.0))
        return float(min(1.0, max(0.0, p)))


def fmt_med_iqr(med: float, iqr: float, decimals: int = 2) -> str:
    if math.isnan(med):
        return "-"
    return f"{med:.{decimals}f} ± {iqr:.{decimals}f}"


def effective_runtime(df: pd.DataFrame) -> pd.Series:
    """Runtime used for scaling/quality analysis: anytime solvers use time-to-
    initial-solution (their total runtime ~= budget)."""
    eff = df["runtime_ms"].astype(float).copy()
    is_star = df["solver"].astype(str).str.contains("lacam_star")
    has_init = df["initial_runtime_ms"].notna() & (df["initial_runtime_ms"] >= 0)
    eff[is_star & has_init] = df["initial_runtime_ms"][is_star & has_init]
    return eff


def compute_loglog_slopes(df_mapf: pd.DataFrame) -> pd.DataFrame:
    """Empirical runtime scaling exponent alpha: log10(T) ~ alpha*log10(N) + c."""
    rows = []
    solved_df = df_mapf[df_mapf["solved"] == 1].copy()
    if solved_df.empty:
        return pd.DataFrame()
    solved_df["eff_runtime_ms"] = np.maximum(effective_runtime(solved_df).to_numpy(), 0.5)
    for (exp_name, map_name, solver), grp in solved_df.groupby(["experiment", "map", "solver"]):
        med_by_n = grp.groupby("agents")["eff_runtime_ms"].median().reset_index()
        if len(med_by_n) < 2:
            continue
        x = np.log10(med_by_n["agents"].to_numpy(dtype=float))
        y = np.log10(med_by_n["eff_runtime_ms"].to_numpy(dtype=float))
        slope, intercept = np.polyfit(x, y, 1)
        y_pred = slope * x + intercept
        ss_res = float(np.sum((y - y_pred) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
        rows.append(
            {
                "experiment": exp_name,
                "map": map_name,
                "solver": solver,
                "alpha_exponent": round(float(slope), 3),
                "r2": round(float(r2), 4),
                "n_points": len(med_by_n),
            }
        )
    return pd.DataFrame(rows)


def hardware_info() -> List[str]:
    """CPU / RAM / OS lines for the report (requirement §3.3: record hardware)."""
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
    uname = platform.platform()
    return [f"- CPU: `{cpu}`", f"- RAM: {ram_gb}", f"- OS: `{uname}`"]


# ----------------------------- plots -----------------------------------------

def generate_plots(
    df_mapf: pd.DataFrame,
    df_ll: pd.DataFrame,
    slope_df: pd.DataFrame,
    raw_dir: Path,
    plots_dir: Path,
    exp_time_limit: Dict[str, int],
    anytime_panels: List[Dict[str, Any]],
) -> List[str]:
    plots_dir.mkdir(parents=True, exist_ok=True)
    generated: List[str] = []

    slope_lookup: Dict[Tuple[str, str], float] = {}
    if not slope_df.empty:
        for _, r in slope_df.iterrows():
            slope_lookup[(r["experiment"], r["map"], r["solver"])] = float(r["alpha_exponent"])

    if not df_mapf.empty:
        # Group per experiment × map (same map can appear in several experiments
        # with different time limits — never mix them in one figure).
        for (exp_name, map_name), mdf in df_mapf.groupby(["experiment", "map"]):
            map_stem = Path(map_name).stem
            tlim = exp_time_limit.get(exp_name, 10)
            tag = f"{exp_name}__{map_stem}"
            solvers_here = _ordered_solvers(mdf["solver"].unique(), SOLVER_ORDER)

            # 1. Success Rate vs N (±0.8% visual offsets so overlapping 100% lines stay legible)
            fig, ax = plt.subplots(figsize=(7.2, 4.4))
            for solver in solvers_here:
                sdf = mdf[mdf["solver"] == solver]
                sr = sdf.groupby("agents")["solved"].mean() * 100.0
                meta = solver_meta(solver)
                y_vals = np.where(sr.values >= 99.9, sr.values + meta["sr_offset"], sr.values)
                ax.plot(sr.index, y_vals, color=meta["color"], marker=meta["marker"], linestyle=meta["linestyle"],
                        linewidth=2.0, markersize=6, label=meta["label"], zorder=meta["zorder"])
            ax.axhline(100.0, color="gray", linestyle=":", linewidth=0.8, alpha=0.6)
            ax.set_title(f"Success Rate (%) — {map_stem} [{exp_name}, t_lim = {tlim}s]")
            ax.set_xlabel("Number of Agents (N)")
            ax.set_ylabel("Success Rate (%)")
            ax.set_ylim(-6, 107)
            ax.grid(True, linestyle="--", alpha=0.4)
            ax.legend(fontsize=8.5, loc="best")
            fig.tight_layout()
            out1 = plots_dir / f"success_rate_{tag}.png"
            fig.savefig(out1, dpi=150)
            plt.close(fig)
            generated.append(out1.name)

            solved_m = mdf[mdf["solved"] == 1].copy()
            if not solved_m.empty:
                # 2. Suboptimality (SoC / LB) median + IQR
                fig, ax = plt.subplots(figsize=(7.2, 4.4))
                for solver in solvers_here:
                    sdf = solved_m[solved_m["solver"] == solver]
                    if sdf.empty:
                        continue
                    stats = sdf.groupby("agents")["suboptimality"].agg(
                        med=lambda s: float(np.median(s)),
                        q25=lambda s: float(np.percentile(s, 25)),
                        q75=lambda s: float(np.percentile(s, 75)),
                    )
                    meta = solver_meta(solver)
                    ax.plot(stats.index, stats["med"], color=meta["color"], marker=meta["marker"],
                            linestyle=meta["linestyle"], linewidth=2.0, markersize=6,
                            label=meta["label"], zorder=meta["zorder"])
                    if len(stats) > 0 and (stats["q75"] - stats["q25"]).max() > 1e-6:
                        ax.fill_between(stats.index, stats["q25"], stats["q75"], color=meta["color"], alpha=0.16)
                ax.axhline(1.0, color="gray", linestyle=":", linewidth=1.2, label="LB optimal (1.0)")
                ax.set_title(f"Suboptimality (SoC / LB, Median & IQR) — {map_stem} [{exp_name}]")
                ax.set_xlabel("Number of Agents (N)")
                ax.set_ylabel("Suboptimality Ratio (SoC / LB)")
                ax.grid(True, linestyle="--", alpha=0.4)
                ax.legend(fontsize=8.5, loc="best")
                fig.tight_layout()
                out2 = plots_dir / f"suboptimality_{tag}.png"
                fig.savefig(out2, dpi=150)
                plt.close(fig)
                generated.append(out2.name)

                # 3. Log-log runtime scaling with alpha labels + time-limit marker
                fig, ax = plt.subplots(figsize=(7.2, 4.4))
                solved_m["eff_ms"] = np.maximum(effective_runtime(solved_m).to_numpy(), 0.5)
                for solver in solvers_here:
                    sdf = solved_m[solved_m["solver"] == solver]
                    if sdf.empty:
                        continue
                    med = sdf.groupby("agents")["eff_ms"].median()
                    meta = solver_meta(solver)
                    alpha_val = slope_lookup.get((exp_name, map_name, solver))
                    lbl = f"{meta['label']} [α={alpha_val:.2f}]" if alpha_val is not None else meta["label"]
                    ax.loglog(med.index, med.values, color=meta["color"], marker=meta["marker"],
                              linestyle=meta["linestyle"], linewidth=2.0, markersize=6, label=lbl,
                              zorder=meta["zorder"])
                ax.axhline(float(tlim) * 1000.0, color="#d62728", linestyle="--", linewidth=1.0, alpha=0.55,
                           label=f"Time limit ({tlim} s)")
                ax.set_title(f"Log–Log Runtime Scaling — {map_stem} [{exp_name}]")
                ax.set_xlabel("Number of Agents (N)")
                ax.set_ylabel("Median Time to Initial Solution (ms, floor=0.5)")
                ax.set_ylim(0.35, float(tlim) * 2600.0)
                ax.grid(True, which="both", linestyle="--", alpha=0.35)
                ax.legend(fontsize=8.0, loc="best")
                fig.tight_layout()
                out3 = plots_dir / f"runtime_loglog_{tag}.png"
                fig.savefig(out3, dpi=150)
                plt.close(fig)
                generated.append(out3.name)

    # 4. Anytime convergence (panels from config; solver auto-detected per exp/map)
    if anytime_panels:
        fig, axes = plt.subplots(1, max(1, len(anytime_panels)), figsize=(6.1 * max(1, len(anytime_panels)), 4.5), sharey=False, squeeze=False)
        has_anytime = False
        for ax, panel in zip(axes[0], anytime_panels):
            exp_name = panel["exp"]
            mstem = Path(panel["map"]).stem
            # detect which solver produced anytime traces for this exp+map
            star_solver = None
            for jf in raw_dir.glob(f"{exp_name}__*__{mstem}__N{panel['ns'][0]}__s*.json"):
                rec = json.loads(jf.read_text(encoding="utf-8"))
                if rec.get("solved") == 1 and rec.get("anytime_trace"):
                    star_solver = rec["solver"]
                    break
            if star_solver is None:
                ax.set_title(f"{panel.get('title', mstem)}\n(no anytime data yet)")
                ax.set_xlabel("Elapsed Time (ms)")
                ax.set_ylabel("Median Suboptimality (SoL / LB)")
                continue
            for n in panel.get("ns", []):
                recs = []
                for jf in sorted(raw_dir.glob(f"{exp_name}__{star_solver}__{mstem}__N{n}__s*.json")):
                    rec = json.loads(jf.read_text(encoding="utf-8"))
                    if rec.get("solved") == 1 and rec.get("anytime_trace"):
                        recs.append(rec)
                if not recs:
                    continue
                has_anytime = True
                init_ts = [float(r["initial_runtime_ms"]) for r in recs]
                init_subs = [float(r["anytime_trace"][0]["suboptimality"]) for r in recs]
                med_init_t = float(np.median(init_ts))
                xs = [med_init_t]
                ys = [med_init_sub := float(np.median(init_subs))]
                t_max = exp_time_limit.get(exp_name, 10) * 1000.0
                grid = np.linspace(med_init_t, t_max, 12)
                for tg in grid[1:]:
                    vals = []
                    for r in recs:
                        cands = [float(pt["suboptimality"]) for pt in r["anytime_trace"] if float(pt["t_ms"]) <= tg]
                        vals.append(min(cands) if cands else float(r["anytime_trace"][0]["suboptimality"]))
                    xs.append(float(tg))
                    ys.append(min(ys[-1], float(np.median(vals))))
                ax.plot(xs, ys, marker="o", linewidth=2.0, markersize=4, label=f"N = {n} (k={len(recs)})")
            ax.set_title(panel.get("title", f"{mstem}"))
            ax.set_xlabel("Elapsed Time (ms)")
            ax.set_ylabel("Median Suboptimality (SoL / LB)")
            ax.set_xlim(-20, exp_time_limit.get(exp_name, 10) * 1040)
            ax.grid(True, linestyle="--", alpha=0.4)
            ax.legend(fontsize=8.5, loc="best")
        if has_anytime:
            fig.suptitle("LaCAM* Anytime Convergence (checkpoints aligned; internal Sum of Loss / LB — see METRICS.md §4)", fontsize=12)
            fig.tight_layout(rect=[0, 0, 1, 0.94])
            out4 = plots_dir / "anytime_convergence.png"
            fig.savefig(out4, dpi=150)
            generated.append(out4.name)
        plt.close(fig)

    # 5. Lifelong MAPD (throughput & service time, median ± IQR)
    if not df_ll.empty:
        ll_solvers = _ordered_solvers(df_ll["solver"].unique(), LIFELONG_ORDER)
        map_name = df_ll["map"].iloc[0]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.4))
        for solver in ll_solvers:
            sdf = df_ll[df_ll["solver"] == solver]
            meta = solver_meta(solver)
            tp_stats = sdf.groupby("agents")["throughput"].agg(
                med=lambda s: float(np.median(s)),
                q25=lambda s: float(np.percentile(s, 25)),
                q75=lambda s: float(np.percentile(s, 75)),
            )
            ax1.plot(tp_stats.index, tp_stats["med"], color=meta["color"], marker=meta["marker"],
                     linestyle=meta["linestyle"], linewidth=2.0, markersize=6, label=meta["label"])
            ax1.fill_between(tp_stats.index, tp_stats["q25"], tp_stats["q75"], color=meta["color"], alpha=0.18)
            st_stats = sdf.groupby("agents")["service_time"].agg(
                med=lambda s: float(np.median(s)),
                q25=lambda s: float(np.percentile(s, 25)),
                q75=lambda s: float(np.percentile(s, 75)),
            )
            ax2.plot(st_stats.index, st_stats["med"], color=meta["color"], marker=meta["marker"],
                     linestyle=meta["linestyle"], linewidth=2.0, markersize=6, label=meta["label"])
            ax2.fill_between(st_stats.index, st_stats["q25"], st_stats["q75"], color=meta["color"], alpha=0.18)
        ax1.axhline(1.0, color="gray", linestyle=":", linewidth=1.0, label="Task arrival ceiling (1.0)")
        ax1.set_title("Throughput vs Agents (Median & IQR)")
        ax1.set_xlabel("Number of Agents (N)")
        ax1.set_ylabel("Throughput (tasks finished / step)")
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(fontsize=8.5, loc="best")
        ax2.set_title("Service Time vs Agents (Median & IQR)")
        ax2.set_xlabel("Number of Agents (N)")
        ax2.set_ylabel("Service Time (steps / task)")
        ax2.grid(True, linestyle="--", alpha=0.4)
        ax2.legend(fontsize=8.5, loc="best")
        exp_name = df_ll["experiment"].iloc[0]
        fig.suptitle(f"Lifelong MAPD on {Path(map_name).stem} [{exp_name}]", fontsize=12)
        fig.tight_layout(rect=[0, 0, 1, 0.94])
        out5 = plots_dir / "lifelong_throughput.png"
        fig.savefig(out5, dpi=150)
        plt.close(fig)
        generated.append(out5.name)

    return generated


# ----------------------------- report ----------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze Topic 10 benchmark outputs and generate plots.")
    parser.add_argument("--results-dir", default="benchmarks/results")
    parser.add_argument("--config", default="benchmarks/config.yaml")
    args = parser.parse_args()

    results_dir = REPO_ROOT / args.results_dir
    raw_dir = results_dir / "raw"
    plots_dir = results_dir / "plots"
    cfg = yaml.safe_load((REPO_ROOT / args.config).read_text(encoding="utf-8"))
    mr = cfg.get("minimum_req", {})
    stats_cfg = cfg.get("stats", {})
    plots_cfg = cfg.get("plots", {})

    exp_keys = [k for k in mr.keys()]
    exp_time_limit = {k: int(v.get("time_limit_sec", 10)) for k, v in mr.items() if isinstance(v, dict)}
    lifelong_exps = [k for k, v in mr.items() if isinstance(v, dict) and "map" in v and "solvers" in v and "instances" not in v]

    summary_csv = results_dir / "summary.csv"
    if not summary_csv.exists():
        raise FileNotFoundError(f"Missing {summary_csv}. Run benchmarks/run_all.py first.")
    df = pd.read_csv(summary_csv)
    if df.empty:
        raise SystemExit("summary.csv is empty — nothing to analyze yet.")

    lifelong_exps = [
        k
        for k, v in mr.items()
        if isinstance(v, dict) and "map" in v and "solvers" in v and "instances" not in v
    ]

    def is_lifelong(exp: Any) -> bool:
        return exp in lifelong_exps or "lifelong" in str(exp)

    # Smoke data (pipeline test) is kept only while no real benchmark data exists.
    is_smoke = df["experiment"].astype(str).str.startswith("smoke")
    has_real = bool((~is_smoke).any())
    df_real = df[~is_smoke].copy()
    df = df_real if has_real else df
    excluded_smoke = int(is_smoke.sum()) if has_real else 0

    df_ll = df[df["experiment"].map(is_lifelong) | df["backend"].eq("pibt2_mapd")].copy()
    df_mapf = df.drop(df_ll.index).copy()

    exp_title = lambda e: f"{e} (time limit {exp_time_limit.get(e, 10)} s)"

    lines: List[str] = [
        "# Topic 10 MAPF Benchmark Analysis Report",
        "",
        f"Generated from `summary.csv`: **{len(df)}** records "
        f"({len(df_mapf)} one-shot MAPF, {len(df_ll)} lifelong MAPD)"
        + (f" — excluded {excluded_smoke} smoke-test rows." if excluded_smoke else ""),
        "",
        "Quy ước: số liệu = **median ± IQR** trên các seed đã giải; lượt timeout "
        "không vào median runtime nhưng vẫn tính vào success rate (METRICS.md §5).",
        "",
        "## 0. Phần cứng & bộ nhớ đỉnh",
        "",
    ]
    lines += hardware_info()
    lines += ["", f"Cấu hình chạy: `{cfg.get('hardware', {}).get('notes', '')}`", ""]

    slope_df = pd.DataFrame()

    # --- Section 1: main metrics per experiment -------------------------------
    if not df_mapf.empty:
        lines.append("## 1. One-Shot MAPF Metrics (median ± IQR, grouped by experiment)")
        lines.append("")
        for exp_name in exp_keys:
            edf = df_mapf[df_mapf["experiment"] == exp_name]
            if edf.empty:
                continue
            lines.append(f"### 1.{exp_keys.index(exp_name) + 1} {exp_title(exp_name)}")
            lines.append("")
            lines.append(
                "| Map | N | Solver | Runs | Validated | Success Rate | Init Time (ms) | Total Time (ms) "
                "| SoC (Med ± IQR) | Makespan (Med ± IQR) | SoC/LB | Peak Mem (MB) |"
            )
            lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for (map_name, n), mgrp in edf.groupby(["map", "agents"]):
                for solver in _ordered_solvers(mgrp["solver"].unique(), SOLVER_ORDER):
                    grp = mgrp[mgrp["solver"] == solver]
                    sr = grp["solved"].mean() * 100.0
                    solved_g = grp[grp["solved"] == 1]
                    val_rate = (solved_g["validated"].astype(bool).mean() * 100.0) if not solved_g.empty else 0.0
                    rt_med, rt_iqr = median_iqr(solved_g["runtime_ms"])
                    init_series = solved_g["initial_runtime_ms"].where(solved_g["initial_runtime_ms"] >= 0, solved_g["runtime_ms"])
                    irt_med, irt_iqr = median_iqr(init_series)
                    soc_med, soc_iqr = median_iqr(solved_g["sum_of_costs"])
                    mk_med, mk_iqr = median_iqr(solved_g["makespan"])
                    sub_med, sub_iqr = median_iqr(solved_g["suboptimality"])
                    pm_med, _ = median_iqr(grp["peak_mem_mb"])
                    lines.append(
                        f"| {map_name} | {n} | `{solver}` | {len(grp)} | {val_rate:.0f}% | {sr:.1f}% | "
                        f"{fmt_med_iqr(irt_med, irt_iqr, 1)} | {fmt_med_iqr(rt_med, rt_iqr, 1)} | "
                        f"{fmt_med_iqr(soc_med, soc_iqr, 1)} | {fmt_med_iqr(mk_med, mk_iqr, 1)} | "
                        f"{fmt_med_iqr(sub_med, sub_iqr, 3)} | {fmt_med_iqr(pm_med, 0.0, 1)} |"
                    )
            lines.append("")

        # --- Section 2: log-log alpha -----------------------------------------
        slope_df = compute_loglog_slopes(df_mapf)
        if not slope_df.empty:
            lines.append("## 2. Log-Log Empirical Runtime Scaling ($T \\propto N^\\alpha$, time-to-initial-solution)")
            lines.append("")
            lines.append("| Experiment | Map | Solver | $\\alpha$ | $R^2$ | Distinct $N$ |")
            lines.append("|---|---|---|---:|---:|---:|")
            for _, r in slope_df.iterrows():
                lines.append(
                    f"| {r['experiment']} | {r['map']} | `{r['solver']}` | {r['alpha_exponent']:.3f} | {r['r2']:.4f} | {r['n_points']} |"
                )
            lines.append("")

        # --- Section 3: optimality gap (%) vs configured reference -------------
        gap_ref_cfg = stats_cfg.get("gap_reference", {})
        solved_only = df_mapf[df_mapf["solved"] == 1]
        if not solved_only.empty:
            lines.append("## 3. Optimality Gap (%) vs Reference Solver")
            lines.append("")
            for exp_name in exp_keys:
                sub_exp = solved_only[solved_only["experiment"] == exp_name]
                if sub_exp.empty:
                    continue
                ref_solver = gap_ref_cfg.get(exp_name, gap_ref_cfg.get("default", "eecbs"))
                if ref_solver not in set(sub_exp["solver"]):
                    continue
                lines.append(f"### 3.{exp_keys.index(exp_name) + 1} {exp_title(exp_name)} — gap vs `{ref_solver}`")
                lines.append("")
                lines.append("| Map | N | Solver | Mean Gap (%) vs Reference | Mean Gap (%) vs Lower Bound |")
                lines.append("|---|---:|---|---:|---:|")
                for (map_name, n), grp in sub_exp.groupby(["map", "agents"]):
                    eg = grp[grp["solver"] == ref_solver]["sum_of_costs"]
                    if eg.empty:
                        continue
                    ref_soc = float(eg.median())
                    for solver in _ordered_solvers(grp["solver"].unique(), SOLVER_ORDER):
                        sgrp = grp[grp["solver"] == solver]
                        gap_ref = ((sgrp["sum_of_costs"] - ref_soc) / ref_soc * 100.0).mean()
                        gap_lb = ((sgrp["sum_of_costs"] - sgrp["lower_bound"]) / sgrp["lower_bound"] * 100.0).mean()
                        lines.append(f"| {map_name} | {n} | `{solver}` | {gap_ref:+.2f}% | {gap_lb:.2f}% |")
                lines.append("")

        # --- Section 4: statistical tests (from config `stats`) ----------------
        alpha = float(stats_cfg.get("alpha", 0.05))
        pairwise = stats_cfg.get("pairwise", [])
        vs_reference = stats_cfg.get("vs_reference", [])
        if pairwise or vs_reference:
            lines.append(f"## 4. Statistical Comparison (two-sided Mann–Whitney U, α = {alpha})")
            lines.append("")
            lines.append("| Experiment | Map | N | Metric | Solver A | Solver B | $n_A / n_B$ | $p$-value | Significant |")
            lines.append("|---|---:|---:|---|---|---|---:|---:|:---:|")
            for comp in pairwise:
                exp_name = comp["exp"]
                sub_exp = solved_only[solved_only["experiment"] == exp_name]
                for (map_name, n), grp in sub_exp.groupby(["map", "agents"]):
                    for metric in comp.get("metrics", ["sum_of_costs"]):
                        va = grp[grp["solver"] == comp["a"]][metric].to_numpy()
                        vb = grp[grp["solver"] == comp["b"]][metric].to_numpy()
                        p = mann_whitney_u_pvalue(va, vb)
                        if p is not None:
                            sig = "Yes" if p < alpha else "No"
                            lines.append(
                                f"| {exp_name} | {map_name} | {n} | `{metric}` | `{comp['a']}` | `{comp['b']}` "
                                f"| {len(va)}/{len(vb)} | {p:.4e} | {sig} |"
                            )
            for comp in vs_reference:
                exp_name = comp["exp"]
                ref = comp["reference"]
                sub_exp = solved_only[solved_only["experiment"] == exp_name]
                for (map_name, n), grp in sub_exp.groupby(["map", "agents"]):
                    for metric in comp.get("metrics", ["sum_of_costs"]):
                        ref_vals = grp[grp["solver"] == ref][metric].to_numpy()
                        if len(ref_vals) < 2:
                            continue
                        for other in _ordered_solvers(grp["solver"].unique(), SOLVER_ORDER):
                            if other == ref:
                                continue
                            ovals = grp[grp["solver"] == other][metric].to_numpy()
                            p = mann_whitney_u_pvalue(ref_vals, ovals)
                            if p is not None:
                                sig = "Yes" if p < alpha else "No"
                                lines.append(
                                    f"| {exp_name} | {map_name} | {n} | `{metric}` | `{ref}` | `{other}` "
                                    f"| {len(ref_vals)}/{len(ovals)} | {p:.4e} | {sig} |"
                                )
            lines.append("")

    # --- Section 5: lifelong ---------------------------------------------------
    if not df_ll.empty:
        lines.append("## 5. Lifelong MAPD (exp4 — warehouse)")
        lines.append("")
        lines.append(
            "| Map | N | Solver | Runs | Validated | Tasks Finished (Med ± IQR) | Service Time (steps/task) "
            "| Throughput (tasks/step) | Runtime (ms) | Peak Mem (MB) |"
        )
        lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|")
        for (map_name, n, solver), grp in df_ll.groupby(["map", "agents", "solver"]):
            val = grp["validated"].astype(bool).mean() * 100.0
            tf_m, tf_i = median_iqr(grp["tasks_finished"])
            st_m, st_i = median_iqr(grp["service_time"])
            tp_m, tp_i = median_iqr(grp["throughput"])
            rt_m, rt_i = median_iqr(grp["runtime_ms"])
            pm_med, _ = median_iqr(grp["peak_mem_mb"])
            lines.append(
                f"| {map_name} | {n} | `{solver}` | {len(grp)} | {val:.0f}% | "
                f"{fmt_med_iqr(tf_m, tf_i, 1)} | {fmt_med_iqr(st_m, st_i, 2)} | "
                f"{fmt_med_iqr(tp_m, tp_i, 4)} | {fmt_med_iqr(rt_m, rt_i, 1)} | {fmt_med_iqr(pm_med, 0.0, 1)} |"
            )
        lines.append("")
        # pairwise from config (falls back to ext PIBT-MAPD vs TP)
        alpha = float(stats_cfg.get("alpha", 0.05))
        auto_pair = None
        for comp in stats_cfg.get("pairwise", []):
            if comp["exp"] in lifelong_exps:
                auto_pair = comp
                break
        if auto_pair is None:
            auto_pair = {"exp": lifelong_exps[0], "a": "pibt2_mapd_pibt", "b": "pibt2_mapd_tp",
                         "metrics": ["throughput", "service_time", "runtime_ms"]}
        lines.append(f"### 5.1 Statistical Test (two-sided Mann–Whitney U, α = {alpha}: `{auto_pair['a']}` vs `{auto_pair['b']}`)")
        lines.append("")
        lines.append("| Map | N | Metric | A Median | B Median | $p$-value | Significant |")
        lines.append("|---|---:|---|---:|---:|---:|:---:|")
        sub_ll = df_ll[df_ll["experiment"] == auto_pair["exp"]]
        for (map_name, n), grp in sub_ll.groupby(["map", "agents"]):
            for metric in auto_pair.get("metrics", ["throughput", "service_time", "runtime_ms"]):
                va = grp[grp["solver"] == auto_pair["a"]][metric].to_numpy(dtype=float)
                vb = grp[grp["solver"] == auto_pair["b"]][metric].to_numpy(dtype=float)
                p = mann_whitney_u_pvalue(va, vb)
                if p is not None:
                    dec = 4 if metric == "throughput" else 2
                    sig = "Yes" if p < alpha else "No"
                    lines.append(
                        f"| {map_name} | {n} | `{metric}` | {np.nanmedian(va):.{dec}f} | {np.nanmedian(vb):.{dec}f} | {p:.4e} | {sig} |"
                    )
        lines.append("")

    # --- Section 6: plots index ------------------------------------------------
    anytime_panels = plots_cfg.get("anytime_panels", [])
    plots_generated = generate_plots(df_mapf, df_ll, slope_df, raw_dir, plots_dir, exp_time_limit, anytime_panels)
    if plots_generated:
        lines.append("## 6. Generated Plots (`benchmarks/results/plots/`)")
        lines.append("")
        for p in sorted(plots_generated):
            lines.append(f"- `{p}`")
        lines.append("")

    report_path = results_dir / "report_metrics.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote metrics report to {report_path}")
    print(f"Generated {len(plots_generated)} plots in {plots_dir}")


if __name__ == "__main__":
    main()
