#pragma once

#include "dist_table.h"
#include "hasher.h"
#include "map_loader.h"
#include "pibt.h"
#include "profiler.h"

#include <cstdint>
#include <string>
#include <vector>

struct LacamOptions {
  std::int64_t seed = 0;
  double time_limit_sec = 10.0;
  bool use_swap = true;
  bool dist_init = true;
  std::string hash_algo = "zobrist";
};

struct LacamResult {
  bool solved = false;
  std::vector<std::vector<Cell>> trajectory;
  long long search_iterations = 0;
  long long hl_nodes = 0;
  long long ll_nodes = 0;
  StepStats pibt_stats;
  LacamProfiler profiler;
};

LacamResult solve_lacam(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& starts,
    const std::vector<Cell>& goals,
    const LacamOptions& opts = LacamOptions{});
