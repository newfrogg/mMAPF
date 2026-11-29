#include "lacam.h"

#include "hnode.h"
#include "lnode.h"

#include <algorithm>
#include <chrono>
#include <deque>
#include <random>
#include <stack>
#include <stdexcept>
#include <unordered_set>
#include <utility>
#include <vector>

namespace {

constexpr std::uint64_t kHashSeedSalt = 0x9e3779b97f4a7c15ULL;
constexpr std::size_t kInitialBucketCount = 1024;
constexpr long long kDeadlineCheckMask = 63;

struct ScopedTimer {
  double& acc_ms;
  LacamProfiler::Clock::time_point start;

  explicit ScopedTimer(double& target_ms)
      : acc_ms(target_ms), start(LacamProfiler::Clock::now()) {}
  ~ScopedTimer() {
    acc_ms += LacamProfiler::elapsed_ms(start, LacamProfiler::Clock::now());
  }
};

std::vector<std::vector<Cell>> backtrack_trajectory(const HNode* goal_node) {
  std::vector<std::vector<Cell>> traj;
  for (const HNode* cur = goal_node; cur != nullptr; cur = cur->parent) {
    traj.push_back(cur->C.pos);
  }
  std::reverse(traj.begin(), traj.end());
  return traj;
}

}  // namespace

LacamResult solve_lacam(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& starts,
    const std::vector<Cell>& goals,
    const LacamOptions& opts) {
  using Clock = LacamProfiler::Clock;

  LacamResult res;
  const std::size_t n = starts.size();
  if (n == 0 || goals.size() != n || dist_tables.size() != n || opts.time_limit_sec <= 0.0) {
    return res;
  }

  for (std::size_t i = 0; i < n; ++i) {
    if (dist_tables[i].dist(starts[i]) >= DistTable::INF) {
      return res;
    }
  }

  const auto t_start = Clock::now();
  const auto deadline = t_start + std::chrono::duration<double>(opts.time_limit_sec);
  std::mt19937 rng(static_cast<std::uint32_t>(opts.seed));

  // Build EXPLORED hash table (reuses Hasher & PosPtrEqual from hasher.h)
  const std::uint64_t hash_seed = static_cast<std::uint64_t>(opts.seed) ^ kHashSeedSalt;
  std::unordered_set<const std::vector<Cell>*, Hasher, PosPtrEqual> explored(
      kInitialBucketCount, Hasher(map, n, hash_seed, opts.hash_algo));
  res.profiler.hash_ms += LacamProfiler::elapsed_ms(t_start, Clock::now());

  // std::deque preserves pointer stability on emplace_back
  std::deque<HNode> hnode_pool;
  std::stack<HNode*> open;

  {
    ScopedTimer t(res.profiler.alloc_ms);
    hnode_pool.emplace_back(make_initial_config(starts, dist_tables, opts.dist_init), goals, nullptr);
  }
  HNode* root = &hnode_pool.back();
  res.hl_nodes = 1;
  res.ll_nodes = 1;
  {
    ScopedTimer t(res.profiler.hash_ms);
    explored.insert(&root->C.pos);
  }
  open.push(root);

  std::vector<Cell> constrained_next(n);

  // Core LaCAM DFS loop (Okumura, AAAI 2023, Algorithm 1)
  while (!open.empty()) {
    if ((res.search_iterations & kDeadlineCheckMask) == 0 && Clock::now() >= deadline) {
      break;
    }

    HNode* cur = open.top();
    if (cur->C.pos == goals) {
      res.solved = true;
      res.trajectory = backtrack_trajectory(cur);
      break;
    }

    if (cur->tree_empty()) {
      cur->release_lowlevel_tree();
      open.pop();
      continue;
    }

    ++res.search_iterations;

    const LNode* lnode = nullptr;
    {
      ScopedTimer t(res.profiler.alloc_ms);
      lnode = cur->get_next_lowlevel_node(map, rng, &res.ll_nodes);
    }
    if (lnode == nullptr) {
      continue;
    }

    extract_constraints(lnode, n, &constrained_next);

    Config next_cfg;
    bool ok = false;
    {
      ScopedTimer t(res.profiler.pibt_ms);
      try {
        ok = pibt_step_constrained(
            map, dist_tables, cur->C, constrained_next, rng, &next_cfg, opts.use_swap, &res.pibt_stats);
      } catch (const std::logic_error&) {
        ok = false;
      }
    }
    if (!ok) {
      continue;
    }

    bool seen = false;
    {
      ScopedTimer t(res.profiler.hash_ms);
      seen = (explored.find(&next_cfg.pos) != explored.end());
    }
    if (seen) {
      continue;
    }

    HNode* child = nullptr;
    {
      ScopedTimer t(res.profiler.alloc_ms);
      hnode_pool.emplace_back(std::move(next_cfg), goals, cur);
      child = &hnode_pool.back();
    }
    {
      ScopedTimer t(res.profiler.hash_ms);
      explored.insert(&child->C.pos);
    }

    ++res.hl_nodes;
    ++res.ll_nodes;
    open.push(child);
  }

  res.profiler.hl_nodes = res.hl_nodes;
  res.profiler.ll_nodes = res.ll_nodes;
  res.profiler.search_iterations = res.search_iterations;
  res.profiler.pibt_calls = res.pibt_stats.pibt_calls;
  res.profiler.backtracks = res.pibt_stats.backtracks;
  res.profiler.swap_triggers = res.pibt_stats.swap_triggers;
  res.profiler.swap_pulls = res.pibt_stats.swap_pulls;
  res.profiler.total_ms = LacamProfiler::elapsed_ms(t_start, Clock::now());
  return res;
}
