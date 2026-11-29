#!/usr/bin/env python3
"""
Unified Benchmark Wrapper & Metrics Collector for the Topic 10 MAPF suite.

Backends:
  * external/pibt2 (mapf + mapd), external/lacam3, external/EECBS  — paper repos.
  * json_command — our own solvers (src/tvX_*/build/...) speaking the JSON
    contract (README §5); missing binaries are skipped with a WARN.

Every subprocess runs under /usr/bin/time to record peak RSS (requirement §3.3).
Trajectories are validated independently; SoC/makespan for json_command solvers
are recomputed from the trajectory (solver-declared values kept as declared_*).
"""

import argparse
import csv
import json
import os
import signal
import re
import shlex
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from hardware import capture_hardware
from lifelong_validation import validate_task_log

REPO_ROOT = Path(__file__).resolve().parent.parent
TIME_BIN = Path("/usr/bin/time")


def parse_movingai_map(map_path: Path) -> Tuple[int, int, List[List[bool]]]:
    """Return (width, height, blocked[y][x])."""
    lines = map_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    width = height = 0
    map_start = 0
    for idx, line in enumerate(lines):
        s = line.strip()
        if s.startswith("height "):
            height = int(s.split()[1])
        elif s.startswith("width "):
            width = int(s.split()[1])
        elif s == "map":
            map_start = idx + 1
            break
    grid: List[List[bool]] = []
    for y in range(height):
        row_str = lines[map_start + y].rstrip("\r\n")
        grid.append([c not in (".", "G", "S") for c in row_str[:width]])
    return width, height, grid


def parse_mapd_locations(map_path: Path):
    width, height, blocked = parse_movingai_map(map_path)
    rows = Path(str(map_path) + ".pd").read_text().splitlines()
    if len(rows) != height or any(len(row) != width for row in rows):
        raise ValueError("MAPD .pd dimensions differ from map")
    pickup, parking = [], []
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            if cell in "se":
                if blocked[y][x]:
                    raise ValueError("MAPD endpoint on obstacle")
                (pickup if cell == "s" else parking).append([x, y])
    if len(pickup) < 2 or not parking:
        raise ValueError("MAPD requires task and parking endpoints")
    return pickup, parking


def parse_movingai_scen(scen_path: Path, num_agents: int) -> List[Tuple[int, int, int, int]]:
    """Extract first num_agents (sx, sy, gx, gy) tuples from MovingAI .scen."""
    pairs: List[Tuple[int, int, int, int]] = []
    with scen_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("version"):
                continue
            parts = s.split()
            if len(parts) < 8:
                continue
            sx, sy, gx, gy = int(parts[4]), int(parts[5]), int(parts[6]), int(parts[7])
            pairs.append((sx, sy, gx, gy))
            if len(pairs) >= num_agents:
                break
    if len(pairs) < num_agents:
        raise ValueError(f"{scen_path} only has {len(pairs)} agents, requested {num_agents}")
    return pairs


_COORD_RE = re.compile(r"\((\d+),(\d+)\)")
_MAPD_POS_RE = re.compile(r"\((\d+),(\d+)\)->")


def parse_coord_list(raw: str) -> List[Tuple[int, int]]:
    return [(int(x), int(y)) for x, y in _COORD_RE.findall(raw)]


def parse_mapd_pos_list(raw: str) -> List[Tuple[int, int]]:
    """Extract only current (x,y) positions before '->' in pibt2 mapd solution lines."""
    return [(int(x), int(y)) for x, y in _MAPD_POS_RE.findall(raw)]


def run_with_peak_mem(cmd: List[str], timeout_sec: float) -> Tuple[Optional[subprocess.CompletedProcess], float, Optional[float]]:
    """Run cmd (optionally wrapped in /usr/bin/time) → (proc, wall_ms, peak_mem_mb).

    proc is None on subprocess.TimeoutExpired. peak_mem_mb is the max RSS of the
    child process tree in MB (Linux ru_maxrss = KB), or None when unavailable.
    """
    peak_mb: Optional[float] = None
    if TIME_BIN.exists():
        with tempfile.NamedTemporaryFile(suffix=".mem", delete=False) as tf:
            mem_path = Path(tf.name)
        wrapped = [str(TIME_BIN), "-f", "%M", "-o", str(mem_path)] + cmd
    else:
        mem_path = None
        wrapped = cmd
    t0 = time.perf_counter()
    try:
        child = subprocess.Popen(wrapped, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True, start_new_session=True)
        stdout, stderr = child.communicate(timeout=timeout_sec)
        proc = subprocess.CompletedProcess(wrapped, child.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.communicate()
        wall_ms = (time.perf_counter() - t0) * 1000.0
        if mem_path is not None and mem_path.exists():
            try:
                peak_mb = round(int(mem_path.read_text().strip().splitlines()[-1]) / 1024.0, 2)
            except (ValueError, IndexError):
                peak_mb = None
        if mem_path is not None:
            mem_path.unlink(missing_ok=True)
        return None, wall_ms, peak_mb
    wall_ms = (time.perf_counter() - t0) * 1000.0
    if mem_path is not None:
        if mem_path.exists():
            try:
                peak_mb = round(int(mem_path.read_text().strip().splitlines()[-1]) / 1024.0, 2)
            except (ValueError, IndexError):
                peak_mb = None
            mem_path.unlink(missing_ok=True)
    return proc, wall_ms, peak_mb


def recompute_soc_makespan(traj: List[List[Tuple[int, int]]]) -> Tuple[int, int]:
    """SoC = per-agent last-move timestep (validated trajectories keep agents at
    their goal afterwards); makespan = max of those arrival times."""
    n = len(traj[0])
    t_final = len(traj) - 1
    soc = 0
    makespan = 0
    for i in range(n):
        arrival = 0
        for t in range(t_final, 0, -1):
            if traj[t][i] != traj[t - 1][i]:
                arrival = t
                break
        soc += arrival
        makespan = max(makespan, arrival)
    return soc, makespan


def validate_trajectory(
    map_path: Path,
    starts: List[Tuple[int, int]],
    goals: Optional[List[Tuple[int, int]]],
    traj: List[List[Tuple[int, int]]],
) -> bool:
    """Independently check boundary, obstacles, transitions, vertex & swap conflicts."""
    if not traj or not starts:
        return False
    width, height, blocked = parse_movingai_map(map_path)
    n = len(starts)
    if len(traj[0]) != n or traj[0] != starts:
        return False
    if goals is not None and traj[-1] != goals:
        return False

    for t, cfg in enumerate(traj):
        if len(cfg) != n:
            return False
        seen = set()
        for x, y in cfg:
            if not (0 <= x < width and 0 <= y < height) or blocked[y][x]:
                return False
            if (x, y) in seen:
                return False
            seen.add((x, y))
        if t == 0:
            continue
        prev = traj[t - 1]
        prev_pos_to_agent = {pos: idx for idx, pos in enumerate(prev)}
        for i in range(n):
            ux, uy = prev[i]
            vx, vy = cfg[i]
            if abs(ux - vx) + abs(uy - vy) > 1:
                return False
            other = prev_pos_to_agent.get((vx, vy))
            if other is not None and other != i and cfg[other] == (ux, uy):
                return False
    return True


def parse_keisuke_log(text: str) -> Dict[str, Any]:
    """Parse pibt2 / lacam3 key=value output logs including solution= trajectory."""
    data: Dict[str, Any] = {}
    traj: List[List[Tuple[int, int]]] = []
    in_solution = False
    in_tasks = False
    tasks: List[Dict[str, int]] = []

    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if in_solution:
            if ":" in s:
                _, coords_str = s.split(":", 1)
                coords = parse_mapd_pos_list(coords_str) if "->" in coords_str else parse_coord_list(coords_str)
                if coords:
                    traj.append(coords)
            continue
        if s == "solution=":
            in_solution = True
            in_tasks = False
            continue
        if s == "task=":
            in_tasks = True
            continue
        if in_tasks:
            m = re.match(r"(\d+):(\d+)->(\d+),appear=(\d+),finished=(\d+)", s)
            if m:
                tasks.append(
                    {
                        "id": int(m.group(1)),
                        "appear": int(m.group(4)),
                        "finished": int(m.group(5)),
                    }
                )
            continue
        if "=" in s:
            k, v = s.split("=", 1)
            data[k.strip()] = v.strip()

    data["_trajectory"] = traj
    data["_tasks"] = tasks
    return data


def failed_record(
    solver_name: str,
    backend: str,
    approach: str,
    map_rel: str,
    num_agents: int,
    seed: int,
    wall_ms: float,
    peak_mem_mb: Optional[float] = None,
) -> Dict[str, Any]:
    return {
        "solver": solver_name,
        "backend": backend,
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 0,
        "validated": False,
        "runtime_ms": round(wall_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": -1.0,
        "sum_of_costs": -1,
        "initial_soc": -1,
        "makespan": -1,
        "lower_bound": -1,
        "suboptimality": -1.0,
        "anytime_trace": [],
        "profile_ms": {"bfs": None, "pibt": None, "hash": None, "rewire": None},
        "search_iterations": None,
        "hl_nodes": None,
        "ll_nodes": None,
        "throughput": None,
        "service_time": None,
        "peak_mem_mb": peak_mem_mb,
    }


def run_pibt2_mapf(
    solver_name: str,
    approach: str,
    solver_args: List[str],
    paths_cfg: Dict[str, str],
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
    max_timestep: int,
) -> Dict[str, Any]:
    bin_path = REPO_ROOT / paths_cfg["pibt2_mapf_bin"]
    pibt2_map_dir = REPO_ROOT / paths_cfg["pibt2_map_dir"]
    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    pairs = parse_movingai_scen(scen_abs, num_agents)
    rel_from_pibt2_map = os.path.relpath(map_abs, start=pibt2_map_dir)

    with tempfile.TemporaryDirectory() as tmpdir:
        inst_file = Path(tmpdir) / "instance.txt"
        out_file = Path(tmpdir) / "result.txt"
        lines = [
            f"map_file={rel_from_pibt2_map}",
            f"agents={num_agents}",
            f"seed={seed}",
            "random_problem=0",
            f"max_timestep={max_timestep}",
            f"max_comp_time={time_limit_sec * 1000}",
        ]
        for sx, sy, gx, gy in pairs:
            lines.append(f"{sx},{sy},{gx},{gy}")
        inst_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        cmd = [str(bin_path), "-i", str(inst_file), "-o", str(out_file)] + solver_args
        proc, wall_ms, peak_mb = run_with_peak_mem(cmd, time_limit_sec + 10)
        if proc is None:
            return failed_record(solver_name, "pibt2_mapf", approach, map_rel, num_agents, seed, wall_ms, peak_mb)
        log_text = out_file.read_text(encoding="utf-8") if out_file.exists() else ""

    if not log_text:
        return failed_record(solver_name, "pibt2_mapf", approach, map_rel, num_agents, seed, wall_ms, peak_mb)

    parsed = parse_keisuke_log(log_text)
    solved = int(parsed.get("solved", "0")) == 1
    soc = int(parsed.get("soc", "-1")) if solved else -1
    makespan = int(parsed.get("makespan", "-1")) if solved else -1
    lb = int(parsed.get("lb_soc", "-1"))
    comp_time = float(parsed.get("comp_time", "-1"))
    runtime_ms = comp_time if comp_time >= 0 else wall_ms
    subopt = (soc / lb) if (solved and lb > 0) else -1.0

    validated = False
    if solved and parsed["_trajectory"]:
        starts = [(p[0], p[1]) for p in pairs]
        goals = [(p[2], p[3]) for p in pairs]
        validated = validate_trajectory(map_abs, starts, goals, parsed["_trajectory"])

    return {
        "solver": solver_name,
        "backend": "pibt2_mapf",
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved else 0,
        "validated": validated,
        "runtime_ms": round(runtime_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": round(runtime_ms, 3) if solved else -1.0,
        "sum_of_costs": soc,
        "initial_soc": soc,
        "makespan": makespan,
        "lower_bound": lb,
        "suboptimality": round(subopt, 6) if subopt > 0 else -1.0,
        "anytime_trace": [{"t_ms": round(runtime_ms, 3), "soc": soc, "suboptimality": round(subopt, 6)}]
        if solved
        else [],
        "profile_ms": {"bfs": None, "pibt": None, "hash": None, "rewire": None},
        "search_iterations": None,
        "hl_nodes": None,
        "ll_nodes": None,
        "throughput": None,
        "service_time": None,
        "peak_mem_mb": peak_mb,
    }


def run_lacam3(
    solver_name: str,
    approach: str,
    solver_args: List[str],
    paths_cfg: Dict[str, str],
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
) -> Dict[str, Any]:
    bin_path = REPO_ROOT / paths_cfg["lacam3_bin"]
    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    pairs = parse_movingai_scen(scen_abs, num_agents)

    chk_sec = 5.0
    for idx, tok in enumerate(solver_args):
        if tok == "--checkpoints-duration" and idx + 1 < len(solver_args):
            chk_sec = float(solver_args[idx + 1])

    with tempfile.TemporaryDirectory() as tmpdir:
        out_file = Path(tmpdir) / "result.txt"
        cmd = [
            str(bin_path),
            "-m",
            str(map_abs),
            "-i",
            str(scen_abs),
            "-N",
            str(num_agents),
            "-s",
            str(seed),
            "-t",
            str(int(time_limit_sec)),
            "-v",
            "0",
            "-o",
            str(out_file),
        ] + solver_args

        proc, wall_ms, peak_mb = run_with_peak_mem(cmd, time_limit_sec + 15)
        if proc is None:
            return failed_record(solver_name, "lacam3", approach, map_rel, num_agents, seed, wall_ms, peak_mb)
        log_text = out_file.read_text(encoding="utf-8") if out_file.exists() else ""

    if not log_text:
        return failed_record(solver_name, "lacam3", approach, map_rel, num_agents, seed, wall_ms, peak_mb)

    parsed = parse_keisuke_log(log_text)
    solved = int(parsed.get("solved", "0")) == 1
    soc = int(parsed.get("soc", "-1")) if solved else -1
    makespan = int(parsed.get("makespan", "-1")) if solved else -1
    lb = int(parsed.get("soc_lb", "-1"))
    comp_time = float(parsed.get("comp_time", "-1"))
    init_time = float(parsed.get("comp_time_initial_solution", "-1"))
    init_soc = int(parsed.get("cost_initial_solution", "-1"))
    runtime_ms = comp_time if comp_time >= 0 else wall_ms
    subopt = (soc / lb) if (solved and lb > 0) else -1.0

    anytime_trace: List[Dict[str, Any]] = []
    if solved and init_time >= 0 and init_soc > 0 and lb > 0:
        anytime_trace.append(
            {
                "t_ms": round(init_time, 3),
                "soc": init_soc,
                "suboptimality": round(init_soc / lb, 6),
            }
        )
    chk_raw = parsed.get("checkpoints", "")
    if chk_raw and lb > 0:
        for idx, tok in enumerate(chk_raw.split(",")):
            tok = tok.strip()
            if not tok:
                continue
            val = int(tok)
            if val > 0:
                t_ms = idx * chk_sec * 1000.0
                anytime_trace.append(
                    {"t_ms": round(t_ms, 3), "soc": val, "suboptimality": round(val / lb, 6)}
                )

    validated = False
    if solved and parsed["_trajectory"]:
        starts = [(p[0], p[1]) for p in pairs]
        goals = [(p[2], p[3]) for p in pairs]
        validated = validate_trajectory(map_abs, starts, goals, parsed["_trajectory"])

    return {
        "solver": solver_name,
        "backend": "lacam3",
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved else 0,
        "validated": validated,
        "runtime_ms": round(runtime_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": round(init_time, 3) if init_time >= 0 else -1.0,
        "sum_of_costs": soc,
        "initial_soc": init_soc,
        "makespan": makespan,
        "lower_bound": lb,
        "suboptimality": round(subopt, 6) if subopt > 0 else -1.0,
        "anytime_trace": anytime_trace,
        "profile_ms": {"bfs": None, "pibt": None, "hash": None, "rewire": None},
        "search_iterations": int(parsed["search_iteration"]) if "search_iteration" in parsed else None,
        "hl_nodes": int(parsed["num_high_level_node"]) if "num_high_level_node" in parsed else None,
        "ll_nodes": int(parsed["num_low_level_node"]) if "num_low_level_node" in parsed else None,
        "throughput": None,
        "service_time": None,
        "peak_mem_mb": peak_mb,
    }


def run_pibt2_mapd(
    solver_name: str,
    approach: str,
    solver_args: List[str],
    paths_cfg: Dict[str, str],
    map_rel: str,
    num_agents: int,
    seed: int,
    task_frequency: float,
    task_num: int,
    max_timestep: int,
    time_limit_sec: int,
) -> Dict[str, Any]:
    bin_path = REPO_ROOT / paths_cfg["pibt2_mapd_bin"]
    pibt2_map_dir = REPO_ROOT / paths_cfg["pibt2_map_dir"]
    map_abs = REPO_ROOT / map_rel
    rel_from_pibt2_map = os.path.relpath(map_abs, start=pibt2_map_dir)
    pd_exists = (map_abs.parent / (map_abs.name + ".pd")).exists()

    with tempfile.TemporaryDirectory() as tmpdir:
        inst_file = Path(tmpdir) / "mapd_inst.txt"
        out_file = Path(tmpdir) / "mapd_out.txt"
        lines = [
            f"map_file={rel_from_pibt2_map}",
            f"agents={num_agents}",
            f"seed={seed}",
            f"max_timestep={max_timestep}",
            f"max_comp_time={time_limit_sec * 1000}",
            f"task_frequency={task_frequency}",
            f"task_num={task_num}",
            f"specify_pikup_deliv_locs={1 if pd_exists else 0}",
        ]
        inst_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        cmd = [str(bin_path), "-i", str(inst_file), "-o", str(out_file)] + solver_args
        proc, wall_ms, peak_mb = run_with_peak_mem(cmd, time_limit_sec + 15)
        if proc is None:
            return failed_record(solver_name, "pibt2_mapd", approach, map_rel, num_agents, seed, wall_ms, peak_mb)
        log_text = out_file.read_text(encoding="utf-8") if out_file.exists() else ""

    if not log_text:
        return failed_record(solver_name, "pibt2_mapd", approach, map_rel, num_agents, seed, wall_ms, peak_mb)

    parsed = parse_keisuke_log(log_text)
    makespan = int(parsed.get("makespan", "-1"))
    comp_time = float(parsed.get("comp_time", "-1"))
    tasks = parsed["_tasks"]
    tasks_finished = len(tasks)
    # pibt2's MAPD_Solver::getAverageServiceTime() returns 0 when solved==0 (horizon reached before all task_num finish);
    # compute exact mean service time directly from logged completed tasks.
    service_time = (
        sum(t["finished"] - t["appear"] for t in tasks) / tasks_finished
        if tasks_finished > 0
        else -1.0
    )
    solved = proc.returncode == 0 and makespan >= max_timestep and 0 <= comp_time <= time_limit_sec * 1000
    denom = makespan if makespan > 0 else max_timestep
    throughput = (tasks_finished / denom) if denom > 0 else 0.0

    validated = False
    starts = parse_coord_list(parsed.get("starts", ""))
    if solved and len(starts) == num_agents and len(parsed["_trajectory"]) == max_timestep + 1:
        validated = validate_trajectory(map_abs, starts, None, parsed["_trajectory"])

    return {
        "solver": solver_name,
        "backend": "pibt2_mapd",
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved and validated else 0,
        "validated": validated,
        "runtime_ms": round(comp_time if comp_time >= 0 else wall_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": None,
        "sum_of_costs": None,
        "initial_soc": None,
        "makespan": makespan,
        "lower_bound": None,
        "suboptimality": None,
        "anytime_trace": [],
        "profile_ms": {"bfs": None, "pibt": None, "hash": None, "rewire": None},
        "search_iterations": None,
        "hl_nodes": None,
        "ll_nodes": None,
        "throughput": round(throughput, 6),
        "tasks_finished": tasks_finished,
        "service_time": round(service_time, 4) if service_time >= 0 else None,
        "peak_mem_mb": peak_mb,
    }


def run_eecbs(
    solver_name: str,
    approach: str,
    solver_args: List[str],
    paths_cfg: Dict[str, str],
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
) -> Optional[Dict[str, Any]]:
    bin_path = REPO_ROOT / paths_cfg["eecbs_bin"]
    if not bin_path.exists():
        return None

    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    pairs = parse_movingai_scen(scen_abs, num_agents)

    with tempfile.TemporaryDirectory() as tmpdir:
        stats_csv = Path(tmpdir) / "eecbs_stats.csv"
        paths_txt = Path(tmpdir) / "eecbs_paths.txt"
        cmd = [
            str(bin_path),
            "-m",
            str(map_abs),
            "-a",
            str(scen_abs),
            "-k",
            str(num_agents),
            "-t",
            str(time_limit_sec),
            "-o",
            str(stats_csv),
            f"--outputPaths={paths_txt}",
        ] + solver_args

        proc, wall_ms, peak_mb = run_with_peak_mem(cmd, time_limit_sec + 15)
        if proc is None:
            return failed_record(solver_name, "eecbs", approach, map_rel, num_agents, seed, wall_ms, peak_mb)
        if not stats_csv.exists():
            return failed_record(solver_name, "eecbs", approach, map_rel, num_agents, seed, wall_ms, peak_mb)

        with stats_csv.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            return failed_record(solver_name, "eecbs", approach, map_rel, num_agents, seed, wall_ms, peak_mb)
        row = rows[-1]
        raw_cost = float(row["solution cost"])
        lb = int(float(row["root g value"]))
        runtime_ms = float(row["runtime"]) * 1000.0
        solved = raw_cost >= 0 and paths_txt.exists()
        soc = int(raw_cost) if solved else -1
        makespan = -1
        validated = False

        if solved:
            # EECBS prints Agent i: (row,col)->...; convert to (col,row) and pad to makespan
            agent_paths: List[List[Tuple[int, int]]] = []
            for pline in paths_txt.read_text(encoding="utf-8").splitlines():
                if not pline.strip().startswith("Agent "):
                    continue
                rc_coords = parse_coord_list(pline)
                agent_paths.append([(c, r) for r, c in rc_coords])
            if len(agent_paths) == num_agents and all(agent_paths):
                makespan = max(len(p) - 1 for p in agent_paths)
                traj: List[List[Tuple[int, int]]] = []
                for t in range(makespan + 1):
                    traj.append([p[t] if t < len(p) else p[-1] for p in agent_paths])
                starts = [(p[0], p[1]) for p in pairs]
                goals = [(p[2], p[3]) for p in pairs]
                validated = validate_trajectory(map_abs, starts, goals, traj)

    subopt = (soc / lb) if (solved and lb > 0) else -1.0
    return {
        "solver": solver_name,
        "backend": "eecbs",
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved else 0,
        "validated": validated,
        "runtime_ms": round(runtime_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": round(runtime_ms, 3) if solved else -1.0,
        "sum_of_costs": soc,
        "initial_soc": soc,
        "makespan": makespan,
        "lower_bound": lb,
        "suboptimality": round(subopt, 6) if subopt > 0 else -1.0,
        "anytime_trace": [],
        "profile_ms": {"bfs": None, "pibt": None, "hash": None, "rewire": None},
        "search_iterations": int(float(row.get("#high-level expanded", 0))),
        "hl_nodes": int(float(row.get("#high-level generated", 0))),
        "ll_nodes": int(float(row.get("#low-level generated", 0))),
        "throughput": None,
        "service_time": None,
        "peak_mem_mb": peak_mb,
    }


def run_json_command(
    solver_name: str,
    approach: str,
    cmd_template: str,
    map_rel: str,
    scen_rel: str,
    num_agents: int,
    seed: int,
    time_limit_sec: int,
    max_timestep: int,
) -> Optional[Dict[str, Any]]:
    """Run one of our own solvers (src/tvX_*) speaking the JSON contract (README §5).

    Input file: {map, width, height, grid, starts, goals, seed, time_limit_sec, max_timestep}.
    Expected stdout JSON: {solved, runtime_ms, sum_of_costs, makespan, trajectory}.
    SoC/makespan are recomputed from the trajectory; solver-declared values kept
    in declared_* (mismatch => flagged). Invalid trajectory => counted as failed.
    Returns None when the binary is missing (caller skips with a WARN).
    """
    map_abs = REPO_ROOT / map_rel
    scen_abs = REPO_ROOT / scen_rel
    width, height, blocked = parse_movingai_map(map_abs)
    pairs = parse_movingai_scen(scen_abs, num_agents)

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

    cmd_str = cmd_template.format(
        instance="{instance}",
        seed=seed,
        time_limit_sec=time_limit_sec,
        max_timestep=max_timestep,
    )
    argv = shlex.split(cmd_str)
    if not argv:
        print(f"[WARN] empty cmd for solver `{solver_name}`; skipping.")
        return None
    bin_path = Path(argv[0])
    if not bin_path.is_absolute():
        bin_path = REPO_ROOT / bin_path
    if not bin_path.exists():
        return None

    with tempfile.TemporaryDirectory() as tmpdir:
        inst_file = Path(tmpdir) / "instance.json"
        inst_file.write_text(json.dumps(instance), encoding="utf-8")
        final_argv = [str(bin_path)] + argv[1:]
        final_argv = [a.replace("{instance}", str(inst_file)) for a in final_argv]

        proc, wall_ms, peak_mb = run_with_peak_mem(final_argv, time_limit_sec + 10)
        if proc is None:
            return failed_record(solver_name, "json_command", approach, map_rel, num_agents, seed, wall_ms, peak_mb)

        stdout = proc.stdout if proc.stdout else ""
        try:
            out = json.loads(stdout.strip().splitlines()[-1]) if stdout.strip() else {}
        except json.JSONDecodeError:
            # Solver may print extra lines before the JSON object — find the first '{'
            start = stdout.find("{")
            try:
                out = json.loads(stdout[start:]) if start >= 0 else {}
            except json.JSONDecodeError:
                out = {}

    traj: List[List[Tuple[int, int]]] = []
    for cfg in out.get("trajectory", []):
        traj.append([(int(p[0]), int(p[1])) for p in cfg])

    declared_solved = bool(out.get("solved", False))
    starts = [(p[0], p[1]) for p in pairs]
    goals = [(p[2], p[3]) for p in pairs]
    validated = declared_solved and bool(traj) and validate_trajectory(map_abs, starts, goals, traj)
    solved = bool(validated)

    declared_soc = int(out["sum_of_costs"]) if "sum_of_costs" in out else -1
    declared_mk = int(out["makespan"]) if "makespan" in out else -1
    if validated and traj:
        soc, makespan = recompute_soc_makespan(traj)
        soc_mismatch = "sum_of_costs" in out and declared_soc != soc
    else:
        soc = makespan = -1
        soc_mismatch = False

    lb = -1
    # Own solvers may report a lower bound (optional contract extension)
    if "lower_bound" in out:
        lb = int(out["lower_bound"])
    subopt = (soc / lb) if (solved and lb > 0) else -1.0

    return {
        "solver": solver_name,
        "backend": "json_command",
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved else 0,
        "validated": validated,
        "runtime_ms": round(float(out.get("runtime_ms", wall_ms)), 3) if solved else round(wall_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": round(float(out.get("runtime_ms", wall_ms)), 3) if solved else -1.0,
        "sum_of_costs": soc if solved else -1,
        "initial_soc": soc if solved else -1,
        "makespan": makespan if solved else -1,
        "lower_bound": lb,
        "suboptimality": round(subopt, 6) if subopt > 0 else -1.0,
        "declared_sum_of_costs": declared_soc,
        "declared_makespan": declared_mk,
        "soc_mismatch": soc_mismatch,
        "anytime_trace": out.get("anytime_trace", []),
        "profile_ms": out.get("profile_ms", {"bfs": None, "pibt": None, "hash": None, "rewire": None}),
        "search_iterations": out.get("search_iterations"),
        "hl_nodes": out.get("hl_nodes"),
        "ll_nodes": out.get("ll_nodes"),
        "throughput": None,
        "service_time": None,
        "peak_mem_mb": peak_mb,
    }


def run_lifelong_json_command(
    solver_name: str,
    approach: str,
    cmd_template: str,
    map_rel: str,
    num_agents: int,
    seed: int,
    task_frequency: float,
    task_num: int,
    max_timestep: int,
    time_limit_sec: int,
) -> Optional[Dict[str, Any]]:
    """Lifelong contract for our own MAPD solver (TV3) — may be refined together
    with TV3 (open question #4 in PLAN.md).

    Input JSON: {map, width, height, grid, pickup_locations, parking_locations, num_agents, seed, task_frequency,
    task_num, max_timestep, time_limit_sec} — the solver picks start cells
    itself and reports them in `starts` (warehouse has no .scen).
    Output JSON: {solved, runtime_ms, starts, tasks_finished, throughput,
    service_time, trajectory, tasks}. Trajectory validated with goals=None; task
    ownership, event positions, horizon and metrics independently checked.
    Returns None when the binary is missing.
    """
    map_abs = REPO_ROOT / map_rel
    width, height, blocked = parse_movingai_map(map_abs)

    pickups, parking = parse_mapd_locations(map_abs)
    instance = {
        "pickup_locations": pickups,
        "parking_locations": parking,
        "map": str(map_abs),
        "width": width,
        "height": height,
        "grid": ["".join("#" if b else "." for b in row) for row in blocked],
        "num_agents": num_agents,
        "seed": seed,
        "task_frequency": task_frequency,
        "task_num": task_num,
        "max_timestep": max_timestep,
        "time_limit_sec": time_limit_sec,
    }

    cmd_str = cmd_template.format(
        instance="{instance}",
        seed=seed,
        time_limit_sec=time_limit_sec,
        max_timestep=max_timestep,
    )
    argv = shlex.split(cmd_str)
    bin_path = Path(argv[0])
    if not bin_path.is_absolute():
        bin_path = REPO_ROOT / bin_path
    if not bin_path.exists():
        return None

    with tempfile.TemporaryDirectory() as tmpdir:
        inst_file = Path(tmpdir) / "instance.json"
        inst_file.write_text(json.dumps(instance), encoding="utf-8")
        final_argv = [str(bin_path)] + [a.replace("{instance}", str(inst_file)) for a in argv[1:]]

        proc, wall_ms, peak_mb = run_with_peak_mem(final_argv, time_limit_sec + 10)
        if proc is None:
            return failed_record(solver_name, "json_command", approach, map_rel, num_agents, seed, wall_ms, peak_mb)
        stdout = proc.stdout if proc.stdout else ""

    try:
        out = json.loads(stdout.strip().splitlines()[-1]) if stdout.strip() else {}
    except json.JSONDecodeError:
        start = stdout.find("{")
        try:
            out = json.loads(stdout[start:]) if start >= 0 else {}
        except json.JSONDecodeError:
            out = {}

    try:
        if proc.returncode != 0:
            raise ValueError("solver exited with failure")
        traj = [[tuple(p) for p in cfg] for cfg in out["trajectory"]]
        starts = [tuple(p) for p in out["starts"]]
        runtime = float(out["runtime_ms"])
        validated = (bool(out.get("solved")) and len(starts) == num_agents
                     and all(list(p) in parking for p in starts)
                     and 0 <= runtime <= time_limit_sec * 1000
                     and validate_trajectory(map_abs, starts, None, traj))
        if not validated:
            raise ValueError("invalid or incomplete simulation")
        tasks_finished, throughput, service_time = validate_task_log(
            out, traj, num_agents, max_timestep, task_num, task_frequency, pickups)
        solved = True
    except (ValueError, TypeError, KeyError, IndexError, OverflowError):
        return failed_record(solver_name, "json_command", approach, map_rel,
                             num_agents, seed, wall_ms, peak_mb)

    return {
        "solver": solver_name,
        "backend": "json_command",
        "approach": approach,
        "map": Path(map_rel).name,
        "agents": num_agents,
        "seed": seed,
        "solved": 1 if solved else 0,
        "validated": validated,
        "runtime_ms": round(float(out.get("runtime_ms", wall_ms)), 3) if solved else round(wall_ms, 3),
        "wall_ms": round(wall_ms, 3),
        "initial_runtime_ms": None,
        "sum_of_costs": None,
        "initial_soc": None,
        "makespan": len(traj) - 1 if solved else -1,
        "lower_bound": None,
        "suboptimality": None,
        "anytime_trace": [],
        "profile_ms": out.get("profile_ms", {"bfs": None, "pibt": None, "hash": None, "rewire": None}),
        "search_iterations": None,
        "hl_nodes": None,
        "ll_nodes": None,
        "throughput": round(throughput, 6) if throughput is not None else None,
        "tasks_finished": tasks_finished if tasks_finished >= 0 else None,
        "service_time": round(service_time, 4) if service_time is not None else None,
        "peak_mem_mb": peak_mb,
        "init_ms": out.get("init_ms"),
        "tasks": out["tasks"],
        "trajectory": out["trajectory"],
        "starts": out["starts"],
    }


def raw_result_path(raw_dir: Path, exp_tag: str, solver: str, map_name: str, num_agents: int, seed: int) -> Path:
    map_stem = Path(map_name).stem
    return raw_dir / f"{exp_tag}__{solver}__{map_stem}__N{num_agents}__s{seed}.json"


def save_result(record: Dict[str, Any], raw_dir: Path, exp_tag: str) -> None:
    record["hardware"] = capture_hardware()
    record["experiment"] = exp_tag
    path = raw_result_path(raw_dir, exp_tag, record["solver"], record["map"], record["agents"], record["seed"])
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")


SUMMARY_FIELDS = [
    "experiment",
    "approach",
    "solver",
    "backend",
    "map",
    "agents",
    "seed",
    "solved",
    "validated",
    "runtime_ms",
    "wall_ms",
    "initial_runtime_ms",
    "sum_of_costs",
    "initial_soc",
    "makespan",
    "lower_bound",
    "suboptimality",
    "search_iterations",
    "hl_nodes",
    "ll_nodes",
    "throughput",
    "tasks_finished",
    "service_time",
    "peak_mem_mb",
    "declared_sum_of_costs",
    "declared_makespan",
    "soc_mismatch",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Topic 10 benchmarks against external paper repos.")
    parser.add_argument("--config", default="benchmarks/config.yaml")
    parser.add_argument("--results-dir", help="Override results directory without changing shared config")
    parser.add_argument("--smoke", action="store_true", help="Run fast smoke suite.")
    parser.add_argument("--minimum-req", action="store_true", help="Run full minimum-requirement Topic 10 suite.")
    parser.add_argument("--exp", default="all", help="Experiment key inside minimum_req (or 'all').")
    parser.add_argument("--skip-existing", action="store_true", help="Skip runs whose raw JSON already exists.")
    args = parser.parse_args()

    cfg = yaml.safe_load((REPO_ROOT / args.config).read_text(encoding="utf-8"))
    paths_cfg = cfg["paths"]
    solvers_cfg = cfg["solvers"]
    results_dir = REPO_ROOT / (args.results_dir or paths_cfg["results_dir"])
    raw_dir = results_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    hardware = capture_hardware()
    (results_dir / "hardware.json").write_text(json.dumps(hardware, indent=2) + "\n")

    eecbs_warned = False
    json_missing_warned: set = set()
    records: List[Dict[str, Any]] = []

    def dispatch_mapf(exp_tag: str, sname: str, inst: Dict[str, Any], n: int, seed: int, tlim: int, max_ts: int) -> None:
        nonlocal eecbs_warned
        if args.skip_existing and raw_result_path(raw_dir, exp_tag, sname, inst["map"], n, seed).exists():
            return
        scfg = solvers_cfg[sname]
        backend = scfg["backend"]
        approach = scfg["approach"]
        sargs = list(scfg.get("args", []))
        if backend == "json_command":
            rec = run_json_command(
                sname, approach, scfg["cmd"], inst["map"], inst["scen"], n, seed, tlim, max_ts
            )
            if rec is None:
                if sname not in json_missing_warned:
                    print(f"[WARN] binary missing for own solver `{sname}` (cmd: {scfg['cmd']}); skipping.")
                    json_missing_warned.add(sname)
                return
        elif backend == "pibt2_mapf":
            rec = run_pibt2_mapf(sname, approach, sargs, paths_cfg, inst["map"], inst["scen"], n, seed, tlim, max_ts)
        elif backend == "lacam3":
            rec = run_lacam3(sname, approach, sargs, paths_cfg, inst["map"], inst["scen"], n, seed, tlim)
        elif backend == "eecbs":
            rec = run_eecbs(sname, approach, sargs, paths_cfg, inst["map"], inst["scen"], n, seed, tlim)
            if rec is None:
                if not eecbs_warned:
                    print("[WARN] external/EECBS/build/eecbs missing; skipping EECBS.")
                    eecbs_warned = True
                return
        else:
            raise ValueError(f"Unknown MAPF backend: {backend}")
        save_result(rec, raw_dir, exp_tag)
        records.append(rec)
        print(
            f"[{exp_tag}] {sname:20s} {inst['name']:16s} N={n:<4d} s={seed:<2d} "
            f"solved={rec['solved']} val={rec['validated']} soc={rec['sum_of_costs']} "
            f"lb={rec['lower_bound']} subopt={rec['suboptimality']} t={rec['runtime_ms']}ms"
        )

    def dispatch_lifelong(exp_tag: str, ll: Dict[str, Any]) -> None:
        for n in ll["agent_counts"]:
            for seed in ll["seeds"]:
                for sname in ll["solvers"]:
                    if args.skip_existing and raw_result_path(raw_dir, exp_tag, sname, ll["map"], int(n), int(seed)).exists():
                        continue
                    scfg = solvers_cfg[sname]
                    backend = scfg["backend"]
                    if backend == "pibt2_mapd":
                        rec = run_pibt2_mapd(
                            sname,
                            scfg["approach"],
                            list(scfg.get("args", [])),
                            paths_cfg,
                            ll["map"],
                            int(n),
                            int(seed),
                            float(ll["task_frequency"]),
                            int(ll["task_num"]),
                            int(ll["max_timestep"]),
                            int(ll["time_limit_sec"]),
                        )
                    elif backend == "json_command":
                        rec = run_lifelong_json_command(
                            sname,
                            scfg["approach"],
                            scfg["cmd"],
                            ll["map"],
                            int(n),
                            int(seed),
                            float(ll["task_frequency"]),
                            int(ll["task_num"]),
                            int(ll["max_timestep"]),
                            int(ll["time_limit_sec"]),
                        )
                        if rec is None:
                            if sname not in json_missing_warned:
                                print(f"[WARN] binary missing for own solver `{sname}` (cmd: {scfg['cmd']}); skipping.")
                                json_missing_warned.add(sname)
                            continue
                    else:
                        raise ValueError(f"Unknown lifelong backend: {backend}")
                    save_result(rec, raw_dir, exp_tag)
                    records.append(rec)
                    print(
                        f"[{exp_tag}] {sname:16s} N={n:<3d} s={seed:<2d} solved={rec['solved']} "
                        f"tp={rec['throughput']} st={rec['service_time']} t={rec['runtime_ms']}ms"
                    )

    if args.smoke:
        smoke = cfg["smoke"]
        tlim = int(smoke["time_limit_sec"])
        max_ts = int(smoke["max_timestep"])
        for inst in smoke["instances"]:
            for n in inst["agent_counts"]:
                for seed in smoke["seeds"]:
                    for sname in smoke["solvers"]:
                        dispatch_mapf("smoke_mapf", sname, inst, int(n), int(seed), tlim, max_ts)
        if "lifelong" in smoke:
            dispatch_lifelong("smoke_lifelong", smoke["lifelong"])
    else:
        mr = cfg["minimum_req"]
        for exp_key, ecfg in mr.items():  # giữ thứ tự khai báo trong config
            if args.exp not in ("all", exp_key):
                continue
            if "instances" in ecfg:  # one-shot MAPF: mọi nhóm {solvers, seeds}
                tlim = int(ecfg["time_limit_sec"])
                max_ts = int(ecfg["max_timestep"])
                for inst in ecfg["instances"]:
                    for n in inst["agent_counts"]:
                        for grp in ecfg.values():
                            if not (isinstance(grp, dict) and "solvers" in grp and "seeds" in grp):
                                continue
                            for seed in grp["seeds"]:
                                for sname in grp["solvers"]:
                                    dispatch_mapf(exp_key, sname, inst, int(n), int(seed), tlim, max_ts)
            elif "map" in ecfg and "solvers" in ecfg:  # lifelong
                dispatch_lifelong(exp_key, ecfg)

    all_records = [json.loads(jf.read_text(encoding="utf-8")) for jf in sorted(raw_dir.glob("*.json"))]
    summary_csv = results_dir / "summary.csv"
    with summary_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        for r in all_records:
            writer.writerow({k: r.get(k) for k in SUMMARY_FIELDS})

    print(f"\nSaved {len(records)} new runs; {len(all_records)} total rows in {summary_csv}")


if __name__ == "__main__":
    main()
