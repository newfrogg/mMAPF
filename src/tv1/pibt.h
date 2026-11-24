#pragma once

#include "dist_table.h"
#include "map_loader.h"

#include <random>
#include <vector>

struct Config {
  std::vector<Cell> pos;
  std::vector<double> priority;
  std::vector<double> epsilon;
};

struct StepStats {
  long long pibt_calls = 0;
  long long backtracks = 0;
  long long swap_triggers = 0;
  long long swap_pulls = 0;
};

// Build initial Config with pairwise-distinct epsilon in [0, 1).
// When dist_init is true, initial priority[i] = finite_dist(start_i, goal_i) + epsilon_i;
// otherwise priority[i] = epsilon_i.
Config make_initial_config(
    const std::vector<Cell>& starts,
    const std::vector<DistTable>& dist_tables,
    bool dist_init = true);

// Single-step Priority Inheritance with Backtracking (Okumura et al., AIJ 2022, Alg. 1)
// with optional local two-step swap extension (Okumura, IJCAI 2023, Alg. 4).
// Validates step invariants at the end of every step.
Config pibt_step(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const Config& cur,
    std::mt19937& rng,
    bool use_swap = false,
    StepStats* stats = nullptr);

// Optional constrained-step overload for LaCAM (tv2):
// Any agent i with constrained_next[i].x >= 0 is pre-assigned to constrained_next[i]
// before running PIBT for the remaining agents.
// Returns false if the pre-assigned constraints themselves are invalid or collide.
bool pibt_step_constrained(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const Config& cur,
    const std::vector<Cell>& constrained_next,
    std::mt19937& rng,
    Config* out,
    bool use_swap = false,
    StepStats* stats = nullptr);
