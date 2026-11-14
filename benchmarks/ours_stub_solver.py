#!/usr/bin/env python3
"""
Minimal "ours" solver implementing the JSON contract of compare_with_reference.py.

This is a *placeholder* proving the adapter pipeline works end-to-end TODAY:
it plans agents one by one (prioritized) with space-time A* — each later agent
treats earlier agents' trajectories as moving obstacles. TV1/TV2/TV3 replace
this file with their real PIBT / LaCAM / Lifelong implementations keeping the
same contract:

    input : JSON on a file path passed as argv[1]  (see instance schema below)
    output: JSON on stdout

    instance = {
      "map": abs path, "width": W, "height": H, "grid": ["..#." ...],
      "starts": [[x, y] ...],   # (x, y) = (col, row)
      "goals":  [[x, y] ...],
      "seed": int, "time_limit_sec": int, "max_timestep": int
    }
    result = {
      "solved": bool, "runtime_ms": float,
      "sum_of_costs": int, "makespan": int,
      "trajectory": [[[x, y] per agent] per timestep]   # t=0 == starts
    }
"""

import heapq
import json
import sys
import time
from pathlib import Path


def astar_spacetime(blocked, width, height, start, goal, res_vertex, res_edge, horizon):
    """A* over (x, y, t) with vertex + edge (swap) reservations. Returns list of positions."""
    def h(x, y):
        return abs(x - goal[0]) + abs(y - goal[1])

    open_heap = [(h(*start), 0, start, None)]
    seen = {(start[0], start[1], 0): 0}
    parent = {}
    while open_heap:
        _, t, pos, _prev = heapq.heappop(open_heap)
        if t >= horizon:
            continue
        if pos == goal:
            path = [pos]
            cur = (t, pos)
            while cur in parent:
                cur = parent[cur]
                path.append(cur[1])
            return list(reversed(path))
        x, y = pos
        for nx, ny in ((x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= nx < width and 0 <= ny < height) or blocked[ny][nx]:
                continue
            state = (nx, ny, t + 1)
            if state in res_vertex:
                continue
            if (pos, (nx, ny), t + 1) in res_edge:  # edge (swap) conflict with an earlier agent
                continue
            g = t + 1
            if seen.get(state, 1 << 30) <= g:
                continue
            seen[state] = g
            parent[(g, (nx, ny))] = (t, pos)
            heapq.heappush(open_heap, (g + h(nx, ny), g, (nx, ny), pos))
    return None


def plan_all(instance: dict) -> dict:
    width, height = instance["width"], instance["height"]
    blocked = [[c == "#" for c in row] for row in instance["grid"]]
    starts = [tuple(p) for p in instance["starts"]]
    goals = [tuple(p) for p in instance["goals"]]
    max_t = int(instance["max_timestep"])

    res_vertex: dict = {}   # (x, y, t) -> agent id
    res_edge: dict = {}     # (pos_from, pos_to, t) -> agent id

    # Prioritized planning: fixed order (a cheap stand-in for PIBT's dynamic priorities)
    order = sorted(range(len(starts)), key=lambda i: abs(starts[i][0] - goals[i][0]) + abs(starts[i][1] - goals[i][1]))
    paths: dict = {}
    for i in order:
        path = astar_spacetime(blocked, width, height, starts[i], goals[i], res_vertex, res_edge, max_t)
        if path is None:
            return {"solved": False}
        # occupy trajectory cells (including parked-at-goal) for later agents
        horizon_i = min(max_t, len(path)) if len(path) <= max_t else max_t
        park = path[-1]
        full = path + [park] * (max_t + 1 - len(path))
        for t, pos in enumerate(full):
            res_vertex[(pos[0], pos[1], t)] = i
            if t > 0:
                res_edge[(full[t - 1], pos, t)] = i
                res_edge[(pos, full[t - 1], t)] = i
        paths[i] = path

    horizon = max(len(p) for p in paths.values())
    trajectory = []
    for t in range(horizon):
        trajectory.append([list(paths[i][t] if t < len(paths[i]) else paths[i][-1]) for i in range(len(starts))])
    soc = sum(len(paths[i]) - 1 for i in range(len(starts)))
    return {"solved": True, "trajectory": trajectory, "sum_of_costs": soc, "makespan": horizon - 1}


def main() -> None:
    t0 = time.perf_counter()
    instance = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    result = plan_all(instance)
    result.setdefault("solved", False)
    result["runtime_ms"] = round((time.perf_counter() - t0) * 1000, 3)
    if not result["solved"]:
        result.update({"sum_of_costs": -1, "makespan": -1, "trajectory": []})
    print(json.dumps(result))


if __name__ == "__main__":
    main()
