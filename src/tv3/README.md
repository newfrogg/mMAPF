# TV3 implementation

C++17 Lifelong MAPD follows Algorithms 1 and 3 of
[Okumura et al., AIJ 2022](https://arxiv.org/html/1901.11282).
No external algorithm source was used. JSON I/O uses vendored nlohmann/json
v3.12.0 (MIT; license in `third_party/`).

## Build and verify

From repository root:

```sh
cmake -S src/tv3 -B src/tv3/build -DCMAKE_BUILD_TYPE=Release
cmake --build src/tv3/build -j2
ctest --test-dir src/tv3/build --output-on-failure
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s benchmarks/tests -v
python3 benchmarks/run_all.py --exp exp4_lifelong_mapd --results-dir benchmarks/results/tv3
python3 benchmarks/analyze_and_plot.py --results-dir benchmarks/results/tv3
```

Use `.venv/bin/python` in place of `python3` when dependencies are installed in
that environment. External comparison requires `external/pibt2/build/mapd`, built
as documented in the root README. Only googletest and grid-pathfinding submodules
are required for its headless build; openFrameworks is unnecessary.

## Modules and integration

- `task_generator`: releases `floor((t+1)*frequency)` cumulative tasks, capped at
  `task_num`. At frequency 1, a task is released before each transition, starting
  at t=0. Source and destination are distinct seeded samples of `s` cells.
- `assignment`: free agents seek the nearest unowned pickup. Ownership starts
  only when the agent is physically at that pickup. Owned tasks cannot be
  reassigned. Completing a delivery frees the agent for the next transition.
- `lifelong_loop`: executes the entire horizon even if tasks run out; gives loaded
  robots priority over free robots, then orders by aging with a persistent seeded
  tie order. Counts completion at the resulting timestep.
- `pibt_step`: local, paper-based movement implementation with priority inheritance,
  reservations, backtracking, and edge-swap rejection. `simulate` accepts an injected
  `Stepper`. TV1 currently has no implementation; once its actual headers are
  available, wrap that API in a `Stepper`, preserving task priority and aging.
  No files in TV1 or TV2 are changed.
- `stats_eval.py`: finite-sample median/IQR and two-sided Mann–Whitney U shared by
  analysis and callers. Empty/singleton samples yield no p-value. All ties give 1.
  Failed runs must be filtered by the caller; analysis does this for lifelong.
- `run_all.py`: per-process peak RSS, process-group cleanup on timeout, run-time
  CPU/RAM/OS metadata, independent trajectory and task-event checks.

`warehouse.map.pd` is an overlay: `s` denotes task locations; `e` denotes non-task
parking endpoints. The wrapper validates dimensions and passes both lists as
`pickup_locations` and `parking_locations`, using `(x,y)` coordinates. Starts are
sampled without replacement from `e` cells. N must not exceed the parking count.

The JSON input otherwise follows the existing lifelong wrapper contract. Output
contains starts, T+1 frames, runtime/init milliseconds, `tasks_finished`, throughput,
service time, and every generated task:

```text
{id, pickup:[x,y], delivery:[x,y], release, agent, assigned, finished}
```

Unassigned/uncompleted event fields use -1. A task belongs to at most one agent;
agent ownership intervals cannot overlap. The wrapper checks all events against
positions and recomputes both metrics. Service time is null when no tasks finish.
For this finite-horizon experiment, `solved` means the full valid horizon was
simulated within the compute budget; it does not mean every released task finished.

## Theory and interpretation

PIBT computes one joint move at a time; TP reserves complete space-time paths.
PIBT's recursive inheritance passes a blocked robot's priority to its blocker;
failed attempts backtrack and try other neighboring cells. Reservations prevent
vertex collisions; parent-position rejection prevents head-on swaps. Rotations
of three or more agents remain legal under the project MAPF rules.

For the paper's finite-time reachability guarantee, every adjacent vertex pair must
belong to a simple cycle. Loaded agents have higher priority than free agents;
aging eventually gives an assigned agent highest priority until delivery. Free
agents target the nearest available pickup, making assignment eventually possible
under the paper's assumptions. A finite 500-step collision-free run alone proves
neither completeness nor absence of all forms of livelock.

TP's completeness guarantee uses well-formed instances: enough non-task endpoints
for idle robots, and endpoint connectivity through paths avoiding other endpoints.
Well-formed TP should not deadlock under its assumptions. A timeout at high load
is an empirical compute failure, not evidence against that guarantee. N<=50 is
only the endpoint-count condition on this warehouse, not a general proof of
well-formedness.

Task generation is O(number released). Assignment here scans available tasks for
each free agent, O(N*K) per step. Each new goal BFS costs O(V+E), with cached O(1)
distance lookups afterward and O(U*V) cache memory for U distinct goals. Movement
sorts N agents and at most five candidates per recursive call; PIBT backtracking
visits each undecided agent at most once per step on this grid. Logging costs
O(T*N+K) storage.

Own and external solvers use their own RNG/task generation implementations.
Equal seeds do not mean identical task streams or starts. Comparisons are
independent-sample workload comparisons with equal map, arrival rate and horizon;
these are not paired comparisons of identical task streams. Bonus uses 10 seeds
per N as planned; p-values are exploratory and uncorrected for multiple tests.
E1–E3 still require the project's 30-seed policy. E3 remains a SoC gap table;
existing makespan data remains available for supplementary analysis.
