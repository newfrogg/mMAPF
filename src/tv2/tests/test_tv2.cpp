#include "dist_table.h"
#include "hasher.h"
#include "hnode.h"
#include "json_io.h"
#include "lacam.h"
#include "map_loader.h"
#include "pibt.h"
#include "validator.h"

#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

namespace {

#define CHECK(cond)                                                                      \
  do {                                                                                   \
    if (!(cond)) {                                                                       \
      std::cerr << "CHECK FAILED at " << __FILE__ << ":" << __LINE__ << ": " #cond "\n"; \
      return false;                                                                      \
    }                                                                                    \
  } while (false)

// 1. Unit test: Zobrist & all Hasher algorithms (PLAN_TV2.md §5)
bool test_zobrist_and_hashers() {
  const Map map = make_map_from_grid(5, 5, {
      ".....",
      ".@.@.",
      ".....",
      ".@.@.",
      ".....",
  });
  const std::vector<Cell> cfg_a = {{0, 0}, {4, 0}, {2, 2}, {0, 4}};
  const std::vector<Cell> cfg_a_copy = {{0, 0}, {4, 0}, {2, 2}, {0, 4}};
  const std::vector<Cell> cfg_swapped = {{4, 0}, {0, 0}, {2, 2}, {0, 4}};
  const std::vector<Cell> cfg_shifted = {{1, 0}, {4, 0}, {2, 2}, {0, 4}};

  // Same config -> same hash; different config -> different hash across 10 seeds
  for (std::uint64_t seed = 1; seed <= 10; ++seed) {
    Hasher z(map, cfg_a.size(), seed, "zobrist");
    CHECK(z.hash(cfg_a) == z.hash(cfg_a_copy));
    CHECK(z.hash(cfg_a) != z.hash(cfg_swapped));
    CHECK(z.hash(cfg_a) != z.hash(cfg_shifted));
  }

  // Different seeds produce different Zobrist hashes
  Hasher z1(map, cfg_a.size(), 1, "zobrist");
  Hasher z2(map, cfg_a.size(), 2, "zobrist");
  CHECK(z1.hash(cfg_a) != z2.hash(cfg_a));

  // Verify all other supported hash algorithms
  for (const std::string& algo : {"boost", "fnv1a", "poly"}) {
    Hasher h(map, cfg_a.size(), 1, algo);
    CHECK(h.hash(cfg_a) == h.hash(cfg_a_copy));
    CHECK(h.hash(cfg_a) != h.hash(cfg_swapped));
    CHECK(h.hash(cfg_a) != h.hash(cfg_shifted));
  }

  // Verify HNode* overload & HNodeEqual compare positions (not pointer addresses)
  const std::vector<Cell> goals = {{4, 4}, {0, 4}, {2, 0}, {4, 0}};
  const auto dts = build_dist_tables(map, goals);
  HNode n1(make_initial_config(cfg_a, dts), goals);
  HNode n2(make_initial_config(cfg_a_copy, dts), goals);
  HNode n3(make_initial_config(cfg_swapped, dts), goals);
  HNodeEqual eq;
  CHECK(z1(&n1) == z1(&n2));
  CHECK(eq(&n1, &n2));
  CHECK(!eq(&n1, &n3));

  return true;
}

// 2. Unit test: Validator checks all 5 MAPF rules (PLAN_TV2.md §5)
bool test_validator_5_rules() {
  const Map map = make_map_from_grid(3, 3, {
      "...",
      ".@.",
      "...",
  });
  const std::vector<Cell> starts = {{0, 0}, {2, 0}};
  const std::vector<Cell> goals = {{0, 1}, {2, 1}};

  // Valid trajectory (including stay-in-place and valid follow move)
  const std::vector<std::vector<Cell>> valid_traj = {
      {{0, 0}, {2, 0}},
      {{0, 1}, {2, 1}},
  };
  CHECK(validate_trajectory(map, starts, &goals, valid_traj));

  // Rule 1a: obstacle collision (cell (1,1) is '@')
  const std::vector<std::vector<Cell>> hit_obstacle = {
      {{0, 0}, {2, 0}},
      {{1, 0}, {2, 1}},
      {{1, 1}, {2, 1}},
      {{0, 1}, {2, 1}},
  };
  CHECK(!validate_trajectory(map, starts, &goals, hit_obstacle));

  // Rule 1b: out of bounds
  const std::vector<std::vector<Cell>> out_of_bounds = {
      {{0, 0}, {2, 0}},
      {{-1, 0}, {2, 1}},
      {{0, 1}, {2, 1}},
  };
  CHECK(!validate_trajectory(map, starts, &goals, out_of_bounds));

  // Rule 2: invalid transition (Manhattan > 1 / diagonal teleport)
  const std::vector<std::vector<Cell>> teleport = {
      {{0, 0}, {2, 0}},
      {{1, 1}, {2, 1}},  // diagonal + obstacle
  };
  CHECK(!validate_trajectory(map, starts, &goals, teleport));
  const std::vector<std::vector<Cell>> jump_2 = {
      {{0, 0}, {2, 0}},
      {{0, 2}, {2, 1}},
      {{0, 1}, {2, 1}},
  };
  CHECK(!validate_trajectory(map, starts, &goals, jump_2));

  // Rule 3: vertex collision
  const std::vector<std::vector<Cell>> vertex_col = {
      {{0, 0}, {2, 0}},
      {{1, 0}, {1, 0}},
      {{0, 1}, {2, 1}},
  };
  CHECK(!validate_trajectory(map, starts, &goals, vertex_col));

  // Rule 4: edge / swap conflict
  const std::vector<Cell> s_swap = {{0, 0}, {1, 0}};
  const std::vector<Cell> g_swap = {{1, 0}, {0, 0}};
  const std::vector<std::vector<Cell>> edge_col = {
      {{0, 0}, {1, 0}},
      {{1, 0}, {0, 0}},
  };
  CHECK(!validate_trajectory(map, s_swap, &g_swap, edge_col));

  // Rule 5: wrong goal (fails when goals != nullptr, passes when goals == nullptr)
  const std::vector<std::vector<Cell>> wrong_goal = {
      {{0, 0}, {2, 0}},
      {{0, 0}, {2, 1}},
  };
  CHECK(!validate_trajectory(map, starts, &goals, wrong_goal));
  CHECK(validate_trajectory(map, starts, nullptr, wrong_goal));

  return true;
}

// 3. Unit test: LaCAM validity on small instances including README 5x5 walkthrough (PLAN_TV2.md §5)
bool test_lacam_validity() {
  // 3a. Already at goal
  {
    const Map map = make_map_from_grid(3, 1, {"..."});
    const std::vector<Cell> starts = {{0, 0}, {2, 0}};
    const std::vector<Cell> goals = {{0, 0}, {2, 0}};
    const auto dts = build_dist_tables(map, goals);
    LacamOptions opts;
    opts.seed = 1;
    opts.time_limit_sec = 2.0;
    const LacamResult res = solve_lacam(map, dts, starts, goals, opts);
    CHECK(res.solved);
    CHECK(res.trajectory.size() == 1);
    CHECK(validate_trajectory(map, starts, &goals, res.trajectory));
  }

  // 3b. README §1.3 5x5 warehouse intersection (5 colliding robots)
  {
    const Map map = make_map_from_grid(5, 5, {
        ".....",
        "@@.@@",
        ".....",
        "@@.@@",
        ".....",
    });
    const std::vector<Cell> starts = {{0, 2}, {4, 2}, {2, 1}, {2, 3}, {1, 0}};
    const std::vector<Cell> goals = {{3, 2}, {1, 2}, {2, 4}, {2, 0}, {2, 2}};
    const auto dts = build_dist_tables(map, goals);
    for (int seed = 1; seed <= 10; ++seed) {
      LacamOptions opts;
      opts.seed = seed;
      opts.time_limit_sec = 3.0;
      const LacamResult res = solve_lacam(map, dts, starts, goals, opts);
      CHECK(res.solved);
      CHECK(validate_trajectory(map, starts, &goals, res.trajectory));
      CHECK(res.hl_nodes >= 1);
      CHECK(res.ll_nodes >= 1);
    }
  }

  // 3c. Disconnected / unreachable goal returns solved = false immediately
  {
    const Map map = make_map_from_grid(3, 1, {".@."});
    const std::vector<Cell> starts = {{0, 0}};
    const std::vector<Cell> goals = {{2, 0}};
    const auto dts = build_dist_tables(map, goals);
    LacamOptions opts;
    opts.seed = 1;
    opts.time_limit_sec = 1.0;
    const LacamResult res = solve_lacam(map, dts, starts, goals, opts);
    CHECK(!res.solved);
  }

  return true;
}

// 4. Unit test: Cross-completeness on tv1's deadlock & livelock traps + MovingAI sample (PLAN_TV2.md §5)
bool test_lacam_completeness_deadlock() {
  // 4a. Solve tv1's exact deadlock instance where standalone PIBT gets stuck
  {
    const std::string path = std::string(TV1_SOURCE_DIR) + "/tests/deadlock_instance.json";
    const InstanceData inst = load_instance_json_file(path);
    const Map map = make_map_from_grid(inst.width, inst.height, inst.grid);
    const auto dts = build_dist_tables(map, inst.goals);

    for (int seed = 1; seed <= 5; ++seed) {
      LacamOptions opts;
      opts.seed = seed;
      opts.time_limit_sec = 5.0;
      opts.use_swap = true;
      const LacamResult res = solve_lacam(map, dts, inst.starts, inst.goals, opts);
      CHECK(res.solved);
      CHECK(validate_trajectory(map, inst.starts, &inst.goals, res.trajectory));
    }

    // Even with swap OFF, LaCAM must still solve the deadlock via backtracking (completeness!)
    LacamOptions opts_noswap;
    opts_noswap.seed = 1;
    opts_noswap.time_limit_sec = 5.0;
    opts_noswap.use_swap = false;
    const LacamResult res_noswap = solve_lacam(map, dts, inst.starts, inst.goals, opts_noswap);
    CHECK(res_noswap.solved);
    CHECK(validate_trajectory(map, inst.starts, &inst.goals, res_noswap.trajectory));
  }

  // 4b. Solve tv1's livelock instance
  {
    const std::string path = std::string(TV1_SOURCE_DIR) + "/tests/livelock_instance.json";
    const InstanceData inst = load_instance_json_file(path);
    const Map map = make_map_from_grid(inst.width, inst.height, inst.grid);
    const auto dts = build_dist_tables(map, inst.goals);

    LacamOptions opts;
    opts.seed = 1;
    opts.time_limit_sec = 5.0;
    opts.use_swap = false;
    const LacamResult res = solve_lacam(map, dts, inst.starts, inst.goals, opts);
    CHECK(res.solved);
    CHECK(validate_trajectory(map, inst.starts, &inst.goals, res.trajectory));
  }

  // 4c. Real MovingAI benchmark map: random-32-32-20, N=50
  {
    const std::string map_path = std::string(TV2_REPO_ROOT) + "/data/sample/random-32-32-20.map";
    const std::string scen_path = std::string(TV2_REPO_ROOT) + "/data/sample/random-32-32-20-random-1.scen";
    const Map map = load_map(map_path);
    const auto scen = load_scen(scen_path, 50, &map);
    std::vector<Cell> starts, goals;
    starts.reserve(scen.size());
    goals.reserve(scen.size());
    for (const auto& e : scen) {
      starts.push_back(e.start);
      goals.push_back(e.goal);
    }
    DistTableCache cache(map);
    const auto dts = build_dist_tables(map, goals, &cache);

    LacamOptions opts;
    opts.seed = 1;
    opts.time_limit_sec = 5.0;
    opts.use_swap = true;
    const LacamResult res = solve_lacam(map, dts, starts, goals, opts);
    CHECK(res.solved);
    CHECK(validate_trajectory(map, starts, &goals, res.trajectory));
    CHECK(res.profiler.pibt_ms > 0.0);
  }

  return true;
}

}  // namespace

int main() {
  struct TestCase {
    const char* name;
    bool (*fn)();
  };
  const TestCase tests[] = {
      {"test_zobrist_and_hashers", test_zobrist_and_hashers},
      {"test_validator_5_rules", test_validator_5_rules},
      {"test_lacam_validity", test_lacam_validity},
      {"test_lacam_completeness_deadlock", test_lacam_completeness_deadlock},
  };

  int passed = 0;
  for (const auto& tc : tests) {
    if (!tc.fn()) {
      std::cerr << "[FAIL] " << tc.name << "\n";
      return 1;
    }
    std::cout << "[PASS] " << tc.name << "\n";
    ++passed;
  }
  std::cout << "All " << passed << " tv2 unit tests passed.\n";
  return 0;
}
