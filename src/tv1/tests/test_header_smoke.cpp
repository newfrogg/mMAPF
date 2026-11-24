#include "dist_table.h"
#include "map_loader.h"
#include "pibt.h"
#include "swap_trick.h"

#include <iostream>
#include <random>
#include <vector>

#define SMOKE_CHECK(cond)                                                          \
  do {                                                                             \
    if (!(cond)) {                                                                 \
      std::cerr << "Smoke check failed: " #cond "\n";                              \
      return 1;                                                                    \
    }                                                                              \
  } while (false)

// Compile & run smoke check verifying that tv2 / tv3 can include tv1 public headers
// directly without nlohmann/json or json_io dependencies.
int main() {
  const std::vector<std::string> grid = {
      ".....",
      ".@.@.",
      ".....",
  };
  const Map map = make_map_from_grid(5, 3, grid);
  SMOKE_CHECK(map.is_free(0, 0));
  SMOKE_CHECK(!map.is_free(1, 1));

  DistTableCache cache(map);
  const std::vector<Cell> starts = {{0, 0}, {4, 2}};
  const std::vector<Cell> goals = {{4, 2}, {0, 0}};
  const std::vector<DistTable> dts = build_dist_tables(map, goals, &cache);
  SMOKE_CHECK(dts[0].dist(Cell{4, 2}) == 0);

  Config cfg = make_initial_config(starts, dts, true);
  std::mt19937 rng(42);
  StepStats stats;
  cfg = pibt_step(map, dts, cfg, rng, true, &stats);
  SMOKE_CHECK(cfg.pos.size() == 2);
  SMOKE_CHECK(stats.pibt_calls >= 2);

  // Also check constrained overload intended for tv2 LaCAM
  Config cfg2;
  std::vector<Cell> constraints = {Cell{1, 0}, Cell{-1, -1}};
  const bool ok = pibt_step_constrained(map, dts, cfg, constraints, rng, &cfg2, false, &stats);
  SMOKE_CHECK(ok);
  SMOKE_CHECK(cfg2.pos.size() == 2);

  std::cout << "tv1 public header smoke test passed.\n";
  return 0;
}
