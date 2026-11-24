#pragma once

#include "dist_table.h"
#include "map_loader.h"

#include <vector>

// Local two-step simulation swap detector from:
//   K. Okumura, "Improving LaCAM for Scalable Eventually Optimal Multi-Agent Pathfinding",
//   IJCAI 2023 (arXiv:2305.03632), Section 4.2, Algorithm 4.
//
// IMPORTANT LIMITATIONS & TERMINOLOGY:
// - This detector is a local heuristic (not complete): it only inspects narrow
//   corridors (degree <= 2) via two local emulations and does not make standalone
//   PIBT complete for one-shot MAPF.
// - A "swap operation" (this module) is a valid multi-step maneuver where two
//   agents trade places using a degree >= 3 siding without violating MAPF rules.
// - A "swap conflict" (edge collision) is a forbidden single-step head-on edge
//   traversal u -> v and v -> u, which is always rejected by PIBT.

bool is_swap_required(
    const Map& map,
    const DistTable& dist_pusher,
    const DistTable& dist_puller,
    Cell vp,
    Cell vq);

bool is_swap_possible(
    const Map& map,
    Cell vp,
    Cell vq);

int swap_required_and_possible(
    int agent_i,
    Cell best_cand,
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& cur_pos,
    const std::vector<int>& occupied_cur);
