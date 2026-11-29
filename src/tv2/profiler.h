#pragma once

#include "json_io.h"

#include <chrono>
#include <string>

struct LacamProfiler {
  using Clock = std::chrono::steady_clock;

  double bfs_ms = 0.0;
  double pibt_ms = 0.0;
  double hash_ms = 0.0;
  double alloc_ms = 0.0;
  double total_ms = 0.0;

  long long hl_nodes = 0;
  long long ll_nodes = 0;
  long long search_iterations = 0;
  long long pibt_calls = 0;
  long long backtracks = 0;
  long long swap_triggers = 0;
  long long swap_pulls = 0;

  static double elapsed_ms(Clock::time_point start, Clock::time_point end) noexcept {
    return std::chrono::duration<double, std::milli>(end - start).count();
  }

  ProfileMs to_profile_ms() const noexcept {
    return ProfileMs{bfs_ms, pibt_ms, hash_ms, 0.0};
  }

  std::string format_summary() const;
};
