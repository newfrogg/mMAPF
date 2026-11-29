#include "validator.h"

#include <cstddef>
#include <vector>

bool validate_trajectory(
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
