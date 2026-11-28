#include "profiler.h"

#include <algorithm>
#include <iomanip>
#include <sstream>

namespace {

constexpr int kPrecision = 3;
constexpr int kTimeWidth = 9;
constexpr int kPctWidth = 6;
constexpr double kPercentScale = 100.0;

}  // namespace

std::string LacamProfiler::format_summary() const {
  const double measured = bfs_ms + pibt_ms + hash_ms + alloc_ms;
  const double denom = std::max(total_ms, measured);
  const double other_ms = std::max(0.0, denom - measured);
  auto pct = [&](double v) -> double {
    return denom > 0.0 ? (kPercentScale * v / denom) : 0.0;
  };

  std::ostringstream oss;
  oss << std::fixed << std::setprecision(kPrecision);
  oss << "=== LaCAM Profiler Summary ===\n";
  oss << "Total time : " << denom << " ms\n";
  oss << "  BFS/Init : " << std::setw(kTimeWidth) << bfs_ms << " ms (" << std::setw(kPctWidth) << pct(bfs_ms) << "%)\n";
  oss << "  PIBT     : " << std::setw(kTimeWidth) << pibt_ms << " ms (" << std::setw(kPctWidth) << pct(pibt_ms) << "%)\n";
  oss << "  Hash/Set : " << std::setw(kTimeWidth) << hash_ms << " ms (" << std::setw(kPctWidth) << pct(hash_ms) << "%)\n";
  oss << "  Alloc    : " << std::setw(kTimeWidth) << alloc_ms << " ms (" << std::setw(kPctWidth) << pct(alloc_ms) << "%)\n";
  oss << "  Other    : " << std::setw(kTimeWidth) << other_ms << " ms (" << std::setw(kPctWidth) << pct(other_ms) << "%)\n";
  oss << "Counters   : HNodes=" << hl_nodes
      << ", LNodes=" << ll_nodes
      << ", iterations=" << search_iterations
      << ", pibt_calls=" << pibt_calls
      << ", backtracks=" << backtracks
      << ", swap_triggers=" << swap_triggers
      << ", swap_pulls=" << swap_pulls << "\n";
  return oss.str();
}
