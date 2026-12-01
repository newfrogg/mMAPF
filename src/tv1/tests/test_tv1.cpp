#include "dist_table.h"
#include "json_io.h"
#include "map_loader.h"
#include "pibt.h"
#include "swap_trick.h"

#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <queue>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace {

#define CHECK(cond)                                                                      \
  do {                                                                                   \
    if (!(cond)) {                                                                       \
      std::cerr << "CHECK FAILED at " << __FILE__ << ":" << __LINE__ << ": " #cond "\n"; \
      return false;                                                                      \
    }                                                                                    \
  } while (false)

int forward_bfs_dist(const Map& map, Cell start, Cell goal) {
  if (!map.is_free(start) || !map.is_free(goal)) {
    return DistTable::INF;
  }
  if (start == goal) {
    return 0;
  }
  std::vector<int> dist(static_cast<std::size_t>(map.num_cells()), -1);
  std::queue<Cell> q;
  dist[static_cast<std::size_t>(map.index(start))] = 0;
  q.push(start);
  constexpr std::array<Cell, 4> dirs = {{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};
  while (!q.empty()) {
    const Cell cur = q.front();
    q.pop();
    const int d = dist[static_cast<std::size_t>(map.index(cur))];
    for (const Cell& dir : dirs) {
      const Cell nxt{cur.x + dir.x, cur.y + dir.y};
      if (!map.is_free(nxt)) continue;
      const int nidx = map.index(nxt);
      if (dist[static_cast<std::size_t>(nidx)] == -1) {
        if (nxt == goal) {
          return d + 1;
        }
        dist[static_cast<std::size_t>(nidx)] = d + 1;
        q.push(nxt);
      }
    }
  }
  return DistTable::INF;
}

bool validate_trajectory_cpp(
    const Map& map,
    const std::vector<Cell>& starts,
    const std::vector<Cell>* goals,
    const std::vector<std::vector<Cell>>& traj) {
  if (traj.empty() || starts.empty()) return false;
  const std::size_t n = starts.size();
  if (traj[0].size() != n) return false;
  for (std::size_t i = 0; i < n; ++i) {
    if (traj[0][i] != starts[i]) return false;
  }
  if (goals != nullptr) {
    if (goals->size() != n || traj.back().size() != n) return false;
    for (std::size_t i = 0; i < n; ++i) {
      if (traj.back()[i] != (*goals)[i]) return false;
    }
  }

  for (std::size_t t = 0; t < traj.size(); ++t) {
    const auto& cfg = traj[t];
    if (cfg.size() != n) return false;
    std::vector<int> seen(static_cast<std::size_t>(map.num_cells()), -1);
    for (std::size_t i = 0; i < n; ++i) {
      if (!map.is_free(cfg[i])) return false;
      const int idx = map.index(cfg[i]);
      if (seen[static_cast<std::size_t>(idx)] != -1) return false;
      seen[static_cast<std::size_t>(idx)] = static_cast<int>(i);
    }
    if (t == 0) continue;
    const auto& prev = traj[t - 1];
    std::vector<int> prev_occ(static_cast<std::size_t>(map.num_cells()), -1);
    for (std::size_t i = 0; i < n; ++i) {
      prev_occ[static_cast<std::size_t>(map.index(prev[i]))] = static_cast<int>(i);
    }
    for (std::size_t i = 0; i < n; ++i) {
      if (prev[i].manhattan(cfg[i]) > 1) return false;
      const int other = prev_occ[static_cast<std::size_t>(map.index(cfg[i]))];
      if (other != -1 && other != static_cast<int>(i)) {
        if (traj[t][static_cast<std::size_t>(other)] == prev[i]) return false;
      }
    }
  }
  return true;
}

struct RunResult {
  bool solved = false;
  std::vector<std::vector<Cell>> traj;
  Config final_cfg;
  StepStats stats;
};

RunResult run_pibt_loop(
    const Map& map,
    const std::vector<Cell>& starts,
    const std::vector<Cell>& goals,
    std::uint32_t seed,
    int max_timestep,
    bool use_swap,
    bool dist_init = true) {
  DistTableCache cache(map);
  const std::vector<DistTable> dts = build_dist_tables(map, goals, &cache);
  Config cur = make_initial_config(starts, dts, dist_init);
  std::mt19937 rng(seed);

  RunResult res;
  res.traj.push_back(cur.pos);
  for (int t = 0; t <= max_timestep; ++t) {
    bool at_goal = true;
    for (std::size_t i = 0; i < starts.size(); ++i) {
      if (cur.pos[i] != goals[i]) {
        at_goal = false;
        break;
      }
    }
    if (at_goal) {
      res.solved = true;
      break;
    }
    if (t >= max_timestep) {
      res.solved = false;
      break;
    }
    cur = pibt_step(map, dts, cur, rng, use_swap, &res.stats);
    res.traj.push_back(cur.pos);
  }
  res.final_cfg = cur;
  return res;
}

bool test_dist_table() {
  // Map with obstacles, boundary dead-end, and an isolated unreachable room
  const std::vector<std::string> grid = {
      ".@...#",
      ".@.@@.",
      "...#..",
      "@@.#.@",
      "......",
  };
  const Map map = make_map_from_grid(6, 5, grid);
  // Note: (4,1)/(5,1)/(4,2)/(5,2)/(4,3) are disconnected from (0,0) because of walls?
  // Let's verify: (3,2) is #, (4,1) is @, (3,3) is #, (4,4) is . -> wait (4,3) connects to (4,4)!
  // Let's make an explicitly disconnected cell at (5,0) or build a small isolated pocket:
  const std::vector<std::string> grid2 = {
      "..@..#",
      ".@@.##",
      "......",
      "@@.@@.",
      "..@...",
  };
  const Map map2 = make_map_from_grid(6, 5, grid2);
  // (3,0),(4,0) are free, surrounded by (2,0)=@, (3,1)=., wait (3,1) is free! Let's seal (4,0):
  const std::vector<std::string> grid3 = {
      "..@@..",
      ".@@##.",
      "......",
      "@@..@@",
      "..@...",
  };
  const Map map3 = make_map_from_grid(6, 5, grid3);
  // In map3: (4,0), (5,0) are adjacent to (5,1)=. which connects to (5,2)=. -> connected.
  // Make (0,4) isolated: (0,3)=@, (1,3)=@, (2,4)=@ -> (0,4) and (1,4) form a 2-cell island!
  const std::vector<Cell> test_goals = {{0, 0}, {5, 0}, {5, 4}, {0, 4}};
  for (const Cell& g : test_goals) {
    const DistTable dt(map3, g);
    CHECK(dt.dist(g) == 0);
    CHECK(dt.dist(-1, 0) == DistTable::INF);
    CHECK(dt.dist(6, 0) == DistTable::INF);
    CHECK(dt.dist(0, -1) == DistTable::INF);
    CHECK(dt.dist(0, 5) == DistTable::INF);
    for (int y = 0; y < map3.height; ++y) {
      for (int x = 0; x < map3.width; ++x) {
        const Cell c{x, y};
        const int expected = forward_bfs_dist(map3, c, g);
        CHECK(dt.dist(c) == expected);
      }
    }
  }

  // Test DistTableCache reuse and O(1) shared_ptr copy
  DistTableCache cache(map3);
  const std::vector<Cell> goals = {{0, 0}, {5, 4}, {0, 0}, {0, 4}};
  const std::vector<DistTable> dts = build_dist_tables(map3, goals, &cache);
  CHECK(cache.size() == 3);
  CHECK(dts[0].dist(Cell{0, 2}) == dts[2].dist(Cell{0, 2}));
  CHECK(dts[0].dist(Cell{0, 4}) == DistTable::INF);
  CHECK(dts[3].dist(Cell{0, 0}) == DistTable::INF);
  CHECK(dts[3].dist(Cell{1, 4}) == 1);

  // Also verify loading MovingAI sample maps (both 3-line warehouse.map and 4-line octile)
  const std::string repo_root = TV1_REPO_ROOT;
  const Map wh = load_map(repo_root + "/data/sample/warehouse.map");
  CHECK(wh.width == 35 && wh.height == 21);
  CHECK(wh.num_free_cells() == 635);
  const Map r32 = load_map(repo_root + "/data/sample/random-32-32-10.map");
  CHECK(r32.width == 32 && r32.height == 32);
  CHECK(r32.num_free_cells() == 922);
  const auto scen = load_scen(repo_root + "/data/sample/random-32-32-10-random-1.scen", 20, &r32);
  CHECK(scen.size() == 20);

  return true;
}

bool test_seed_reproducibility() {
  const std::string repo_root = TV1_REPO_ROOT;
  const Map map = load_map(repo_root + "/data/sample/random-32-32-10.map");
  const auto scen = load_scen(repo_root + "/data/sample/random-32-32-10-random-1.scen", 30, &map);
  std::vector<Cell> starts, goals;
  for (const auto& e : scen) {
    starts.push_back(e.start);
    goals.push_back(e.goal);
  }

  const RunResult r1 = run_pibt_loop(map, starts, goals, 777, 500, true);
  const RunResult r2 = run_pibt_loop(map, starts, goals, 777, 500, true);
  CHECK(r1.solved && r2.solved);
  CHECK(r1.traj == r2.traj);
  CHECK(r1.final_cfg.priority == r2.final_cfg.priority);
  CHECK(r1.final_cfg.epsilon == r2.final_cfg.epsilon);
  CHECK(r1.stats.pibt_calls == r2.stats.pibt_calls);
  CHECK(r1.stats.backtracks == r2.stats.backtracks);

  // Verify priority update rule on 1 step (at-goal resets to eps, off-goal += 1)
  const std::vector<std::string> g_small = {"....."};
  const Map m_small = make_map_from_grid(5, 1, g_small);
  const std::vector<Cell> s_small = {{0, 0}, {4, 0}};
  const std::vector<Cell> t_small = {{0, 0}, {2, 0}};  // agent 0 already at goal, agent 1 off goal
  const auto dts = build_dist_tables(m_small, t_small);
  Config c0 = make_initial_config(s_small, dts, false);
  const double p0_init = c0.priority[0];
  const double p1_init = c0.priority[1];
  std::mt19937 rng(1);
  Config c1 = pibt_step(m_small, dts, c0, rng, false);
  CHECK(std::abs(c1.priority[0] - c0.epsilon[0]) < 1e-12);
  CHECK(std::abs(c1.priority[1] - (p1_init + 1.0)) < 1e-12);
  (void)p0_init;

  return true;
}

bool test_validity_100_seeds() {
  const std::string repo_root = TV1_REPO_ROOT;
  const Map map = load_map(repo_root + "/data/sample/random-32-32-10.map");
  const auto scen_all = load_scen(repo_root + "/data/sample/random-32-32-10-random-1.scen", 50, &map);

  int solved_count = 0;
  for (int run = 0; run < 100; ++run) {
    const int n = 10 + (run % 41);  // N in 10..50
    const bool use_swap = (run % 2 == 0);
    std::vector<Cell> starts, goals;
    starts.reserve(static_cast<std::size_t>(n));
    goals.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i) {
      starts.push_back(scen_all[static_cast<std::size_t>(i)].start);
      goals.push_back(scen_all[static_cast<std::size_t>(i)].goal);
    }

    const RunResult r = run_pibt_loop(map, starts, goals, static_cast<std::uint32_t>(run + 1), 1000, use_swap);
    CHECK(validate_trajectory_cpp(map, starts, r.solved ? &goals : nullptr, r.traj));
    if (r.solved) {
      ++solved_count;
    }
  }
  CHECK(solved_count >= 90);
  return true;
}

bool test_deadlock_and_livelock() {
  const std::string tv1_dir = TV1_SOURCE_DIR;

  // 1) Corridor Livelock (IJCAI 2023 Fig. 5 style): --swap off fails, --swap on solves!
  const InstanceData live_inst = load_instance_json_file(tv1_dir + "/tests/livelock_instance.json");
  const Map live_map = make_map_from_grid(live_inst.width, live_inst.height, live_inst.grid);
  const RunResult live_off = run_pibt_loop(
      live_map, live_inst.starts, live_inst.goals,
      static_cast<std::uint32_t>(live_inst.seed), live_inst.max_timestep, false);
  const RunResult live_on = run_pibt_loop(
      live_map, live_inst.starts, live_inst.goals,
      static_cast<std::uint32_t>(live_inst.seed), live_inst.max_timestep, true);

  CHECK(!live_off.solved);
  CHECK(validate_trajectory_cpp(live_map, live_inst.starts, nullptr, live_off.traj));
  CHECK(live_on.solved);
  CHECK(validate_trajectory_cpp(live_map, live_inst.starts, &live_inst.goals, live_on.traj));
  CHECK(live_on.stats.swap_triggers > 0);
  CHECK(live_on.stats.swap_pulls > 0);

  // 2) Deadlock instance (for tv2 LaCAM completeness verification):
  // Pure PIBT (--swap off) fails within max_timestep while remaining collision-free.
  const InstanceData dead_inst = load_instance_json_file(tv1_dir + "/tests/deadlock_instance.json");
  const Map dead_map = make_map_from_grid(dead_inst.width, dead_inst.height, dead_inst.grid);
  const RunResult dead_off = run_pibt_loop(
      dead_map, dead_inst.starts, dead_inst.goals,
      static_cast<std::uint32_t>(dead_inst.seed), dead_inst.max_timestep, false);
  const RunResult dead_on = run_pibt_loop(
      dead_map, dead_inst.starts, dead_inst.goals,
      static_cast<std::uint32_t>(dead_inst.seed), dead_inst.max_timestep, true);

  CHECK(!dead_off.solved);
  CHECK(validate_trajectory_cpp(dead_map, dead_inst.starts, nullptr, dead_off.traj));
  CHECK(!dead_on.solved);
  CHECK(validate_trajectory_cpp(dead_map, dead_inst.starts, nullptr, dead_on.traj));

  return true;
}

bool test_edge_cases() {
  // 1) Single agent (N = 1)
  {
    const Map m = make_map_from_grid(5, 3, {".....", ".@@@.", "....."});
    const std::vector<Cell> goal1 = {{4, 2}};
    const RunResult r = run_pibt_loop(m, {{0, 0}}, goal1, 1, 100, false);
    CHECK(r.solved);
    CHECK(validate_trajectory_cpp(m, {{0, 0}}, &goal1, r.traj));
    CHECK(r.traj.size() - 1 == 6);
  }

  // 2) Start == Goal
  {
    const Map m = make_map_from_grid(3, 3, {"...", "...", "..."});
    const std::vector<Cell> pts = {{0, 0}, {2, 2}};
    const RunResult r = run_pibt_loop(m, pts, pts, 1, 10, true);
    CHECK(r.solved);
    CHECK(r.traj.size() == 1);
    CHECK(validate_trajectory_cpp(m, pts, &pts, r.traj));
  }

  // 3) Unreachable goal (DistTable::INF): clean unsolved, no crash, collision-free
  {
    const Map m = make_map_from_grid(4, 3, {".#..", ".#..", ".#.."});
    const std::vector<Cell> starts = {{0, 0}, {2, 0}};
    const std::vector<Cell> goals = {{3, 2}, {0, 2}};
    const RunResult r = run_pibt_loop(m, starts, goals, 1, 20, true);
    CHECK(!r.solved);
    CHECK(r.traj.size() == 21);  // max_timestep + 1
    CHECK(validate_trajectory_cpp(m, starts, nullptr, r.traj));
  }

  // 4) JSON contract validation errors (missing max_timestep, duplicate starts)
  {
    bool threw_missing_max_ts = false;
    try {
      parse_instance_json(R"({"width":2,"height":2,"grid":["..",".."],"starts":[[0,0]],"goals":[[1,1]]})");
    } catch (const std::exception&) {
      threw_missing_max_ts = true;
    }
    CHECK(threw_missing_max_ts);

    bool threw_dup_starts = false;
    try {
      parse_instance_json(
          R"({"width":2,"height":2,"grid":["..",".."],"starts":[[0,0],[0,0]],"goals":[[1,1],[0,1]],"max_timestep":10})");
    } catch (const std::exception&) {
      threw_dup_starts = true;
    }
    CHECK(threw_dup_starts);
  }

  // 5) pibt_step_constrained: infeasible displaced agent & colliding constraints return false cleanly
  {
    const Map m = make_map_from_grid(3, 1, {"..."});
    const std::vector<Cell> starts = {{0, 0}, {1, 0}};
    const std::vector<Cell> goals = {{2, 0}, {0, 0}};
    const auto dts = build_dist_tables(m, goals);
    const Config cur = make_initial_config(starts, dts, false);
    std::mt19937 rng(1);
    Config out;

    // Agent 1 forced into (0,0) traps agent 0 at dead-end (0,0) because (1,0) would swap-conflict
    const std::vector<Cell> infeasible = {Cell{-1, -1}, Cell{0, 0}};
    CHECK(!pibt_step_constrained(m, dts, cur, infeasible, rng, &out, false));
    CHECK(!pibt_step_constrained(m, dts, cur, infeasible, rng, &out, true));

    // Feasible constraint: agent 0 forced to (1,0) pushes agent 1 to (2,0)
    const std::vector<Cell> feasible = {Cell{1, 0}, Cell{-1, -1}};
    CHECK(pibt_step_constrained(m, dts, cur, feasible, rng, &out, false));
    CHECK(out.pos[0] == (Cell{1, 0}));
    CHECK(out.pos[1] == (Cell{2, 0}));
  }

  return true;
}

bool test_ordered_step() {
  // 1) External order is respected on classic 3-cell swap-conflict corridor "..."
  {
    const Map m = make_map_from_grid(3, 1, {"..."});
    const std::vector<Cell> starts = {{0, 0}, {2, 0}};
    const std::vector<Cell> goals = {{2, 0}, {0, 0}};
    const auto dts = build_dist_tables(m, goals);

    std::mt19937 rng1(42);
    const Config o01 = pibt_step_ordered(m, dts, starts, {0, 1}, rng1);
    CHECK(o01.pos[0] == (Cell{1, 0}));
    CHECK(o01.pos[1] == (Cell{2, 0}));
    CHECK(validate_trajectory_cpp(m, starts, nullptr, {starts, o01.pos}));

    std::mt19937 rng2(42);
    const Config o10 = pibt_step_ordered(m, dts, starts, {1, 0}, rng2);
    CHECK(o10.pos[0] == (Cell{0, 0}));
    CHECK(o10.pos[1] == (Cell{1, 0}));
    CHECK(validate_trajectory_cpp(m, starts, nullptr, {starts, o10.pos}));

    // Adjacent priority inheritance: order [0, 1] pushes agent 1 to (2,0); [1, 0] holds both
    const std::vector<Cell> adj_starts = {{0, 0}, {1, 0}};
    std::mt19937 rng3(42);
    const Config adj01 = pibt_step_ordered(m, dts, adj_starts, {0, 1}, rng3);
    CHECK(adj01.pos[0] == (Cell{1, 0}));
    CHECK(adj01.pos[1] == (Cell{2, 0}));
    CHECK(validate_trajectory_cpp(m, adj_starts, nullptr, {adj_starts, adj01.pos}));

    std::mt19937 rng4(42);
    const Config adj10 = pibt_step_ordered(m, dts, adj_starts, {1, 0}, rng4);
    CHECK(adj10.pos[0] == (Cell{0, 0}));
    CHECK(adj10.pos[1] == (Cell{1, 0}));
    CHECK(validate_trajectory_cpp(m, adj_starts, nullptr, {adj_starts, adj10.pos}));
  }

  // 2) Validation: invalid order (short, extra, negative, out-of-range, duplicate) throws
  {
    const Map m = make_map_from_grid(3, 1, {"..."});
    const std::vector<Cell> starts = {{0, 0}, {2, 0}};
    const std::vector<Cell> goals = {{2, 0}, {0, 0}};
    const auto dts = build_dist_tables(m, goals);
    std::mt19937 rng(1);

    const std::vector<std::vector<int>> bad_orders = {
        {0},
        {0, 1, 2},
        {-1, 0},
        {0, 2},
        {0, 0},
        {1, 1},
    };
    for (const auto& bad : bad_orders) {
      bool threw = false;
      try {
        (void)pibt_step_ordered(m, dts, starts, bad, rng);
      } catch (const std::invalid_argument&) {
        threw = true;
      }
      CHECK(threw);
    }
  }

  // 3) Determinism: identical seed -> identical output & StepStats
  {
    const Map m = make_map_from_grid(4, 4, {"....", "....", "....", "...."});
    const std::vector<Cell> starts = {{0, 0}, {3, 3}, {0, 3}, {3, 0}};
    const std::vector<Cell> goals = {{3, 3}, {0, 0}, {3, 0}, {0, 3}};
    const auto dts = build_dist_tables(m, goals);
    const std::vector<int> order = {2, 0, 3, 1};

    std::mt19937 rng_a(12345);
    std::mt19937 rng_b(12345);
    StepStats stats_a, stats_b;
    const Config out_a = pibt_step_ordered(m, dts, starts, order, rng_a, false, &stats_a);
    const Config out_b = pibt_step_ordered(m, dts, starts, order, rng_b, false, &stats_b);
    CHECK(out_a.pos == out_b.pos);
    CHECK(stats_a.pibt_calls == stats_b.pibt_calls);
    CHECK(stats_a.backtracks == stats_b.backtracks);
    CHECK(validate_trajectory_cpp(m, starts, nullptr, {starts, out_a.pos}));
  }

  return true;
}

}  // namespace

int main() {
  struct Suite {
    const char* name;
    bool (*fn)();
  };
  const Suite suites[] = {
      {"DistTable", test_dist_table},
      {"Seed", test_seed_reproducibility},
      {"Validity100Seeds", test_validity_100_seeds},
      {"DeadlockAndLivelock", test_deadlock_and_livelock},
      {"EdgeCases", test_edge_cases},
      {"OrderedStep", test_ordered_step},
  };

  int failed = 0;
  for (const auto& s : suites) {
    if (s.fn()) {
      std::cout << "[PASS] " << s.name << "\n";
    } else {
      std::cout << "[FAIL] " << s.name << "\n";
      ++failed;
    }
  }
  return failed == 0 ? 0 : 1;
}
