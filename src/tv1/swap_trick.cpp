#include "swap_trick.h"

#include <array>

namespace {

constexpr std::array<Cell, 4> kDirs = {{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};

Cell other_neighbor_in_corridor(const Map& map, Cell c, Cell excluded, bool* found) {
  for (const Cell& d : kDirs) {
    const Cell n{c.x + d.x, c.y + d.y};
    if (map.is_free(n) && n != excluded) {
      *found = true;
      return n;
    }
  }
  *found = false;
  return Cell{};
}

}  // namespace

bool is_swap_required(
    const Map& map,
    const DistTable& dist_pusher,
    const DistTable& dist_puller,
    Cell vp,
    Cell vq) {
  const Cell goal_i = dist_pusher.goal();
  const Cell goal_j = dist_puller.goal();

  // Stamp array avoids per-call heap churn if reused, or bounded single-vector clear.
  std::vector<char> visited_q(static_cast<std::size_t>(map.num_cells()), 0);

  while (vp != vq) {
    const int q_idx = map.index(vq);
    if (q_idx < 0 || q_idx >= map.num_cells() || visited_q[static_cast<std::size_t>(q_idx)]) {
      return false;
    }
    visited_q[static_cast<std::size_t>(q_idx)] = 1;

    const int deg_q = map.degree(vq);
    if (deg_q >= 3) {
      return false;
    }
    if (deg_q <= 1) {
      return true;
    }

    bool found_next = false;
    const Cell u = other_neighbor_in_corridor(map, vq, vp, &found_next);
    if (!found_next) {
      return true;
    }

    // If pusher reached its own goal while puller strictly prefers stepping back
    // onto pusher's goal rather than advancing along the corridor, swapping is required.
    if (vp == goal_i && vq != goal_j && dist_puller.dist(vp) < dist_puller.dist(u)) {
      return true;
    }

    vp = vq;
    vq = u;
  }
  return false;
}

bool is_swap_possible(
    const Map& map,
    Cell vp,
    Cell vq) {
  std::vector<char> visited_p(static_cast<std::size_t>(map.num_cells()), 0);

  while (vp != vq) {
    const int p_idx = map.index(vp);
    if (p_idx < 0 || p_idx >= map.num_cells() || visited_p[static_cast<std::size_t>(p_idx)]) {
      return false;
    }
    visited_p[static_cast<std::size_t>(p_idx)] = 1;

    const int deg_p = map.degree(vp);
    if (deg_p >= 3) {
      return true;
    }
    if (deg_p <= 1) {
      return false;
    }

    bool found_next = false;
    const Cell u = other_neighbor_in_corridor(map, vp, vq, &found_next);
    if (!found_next) {
      return false;
    }

    vq = vp;
    vp = u;
  }
  return false;
}

int swap_required_and_possible(
    int agent_i,
    Cell best_cand,
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& cur_pos,
    const std::vector<int>& occupied_cur) {
  if (best_cand == cur_pos[static_cast<std::size_t>(agent_i)]) {
    return -1;
  }
  if (!map.is_free(best_cand)) {
    return -1;
  }
  const int cand_idx = map.index(best_cand);
  const int agent_j = occupied_cur[static_cast<std::size_t>(cand_idx)];
  if (agent_j == -1 || agent_j == agent_i) {
    return -1;
  }
  // Precondition: narrow corridor (deg <= 2) at best_cand.
  if (map.degree(best_cand) >= 3) {
    return -1;
  }

  const Cell vp = cur_pos[static_cast<std::size_t>(agent_i)];
  const Cell vq = cur_pos[static_cast<std::size_t>(agent_j)];
  if (is_swap_required(map, dist_tables[static_cast<std::size_t>(agent_i)],
                       dist_tables[static_cast<std::size_t>(agent_j)], vp, vq) &&
      is_swap_possible(map, vp, vq)) {
    return agent_j;
  }
  return -1;
}
