#include "pibt.h"
#include "swap_trick.h"

#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <vector>

namespace {

constexpr std::array<Cell, 4> kDirs = {{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};

void validate_step_invariants(
    const Map& map,
    const std::vector<Cell>& cur_pos,
    const std::vector<Cell>& next_pos) {
  const std::size_t n = cur_pos.size();
  if (next_pos.size() != n) {
    throw std::logic_error("PIBT invariant violated: next_pos size != N");
  }

  std::vector<int> occ_next(static_cast<std::size_t>(map.num_cells()), -1);
  std::vector<int> occ_cur(static_cast<std::size_t>(map.num_cells()), -1);

  for (std::size_t i = 0; i < n; ++i) {
    if (!map.is_free(cur_pos[i])) {
      throw std::logic_error("PIBT invariant violated: cur_pos is not free");
    }
    if (!map.is_free(next_pos[i])) {
      throw std::logic_error("PIBT invariant violated: next_pos is not free");
    }
    if (cur_pos[i].manhattan(next_pos[i]) > 1) {
      throw std::logic_error("PIBT invariant violated: transition distance > 1");
    }
    const int cidx = map.index(cur_pos[i]);
    if (occ_cur[static_cast<std::size_t>(cidx)] != -1) {
      throw std::logic_error("PIBT invariant violated: duplicate cur_pos");
    }
    occ_cur[static_cast<std::size_t>(cidx)] = static_cast<int>(i);

    const int nidx = map.index(next_pos[i]);
    if (occ_next[static_cast<std::size_t>(nidx)] != -1) {
      throw std::logic_error("PIBT invariant violated: vertex collision in next_pos");
    }
    occ_next[static_cast<std::size_t>(nidx)] = static_cast<int>(i);
  }

  for (std::size_t i = 0; i < n; ++i) {
    const int nidx = map.index(next_pos[i]);
    const int other = occ_cur[static_cast<std::size_t>(nidx)];
    if (other != -1 && other != static_cast<int>(i)) {
      if (next_pos[static_cast<std::size_t>(other)] == cur_pos[i]) {
        throw std::logic_error("PIBT invariant violated: edge swap conflict");
      }
    }
  }
}

class PibtSolverStep {
public:
  PibtSolverStep(
      const Map& map,
      const std::vector<DistTable>& dist_tables,
      const Config& cur,
      std::mt19937& rng,
      bool use_swap,
      StepStats* stats)
      : map_(map),
        dist_tables_(dist_tables),
        cur_(cur),
        rng_(rng),
        use_swap_(use_swap),
        stats_(stats),
        n_(static_cast<int>(cur.pos.size())),
        occupied_cur_(static_cast<std::size_t>(map.num_cells()), -1),
        occupied_next_(static_cast<std::size_t>(map.num_cells()), -1),
        next_pos_(static_cast<std::size_t>(n_), Cell{-1, -1}),
        assigned_(static_cast<std::size_t>(n_), 0) {
    for (int i = 0; i < n_; ++i) {
      const Cell c = cur_.pos[static_cast<std::size_t>(i)];
      if (!map_.is_free(c)) {
        throw std::invalid_argument("Input config contains blocked or out-of-bounds cell");
      }
      const int idx = map_.index(c);
      if (occupied_cur_[static_cast<std::size_t>(idx)] != -1) {
        throw std::invalid_argument("Input config contains duplicate agent positions");
      }
      occupied_cur_[static_cast<std::size_t>(idx)] = i;
    }
  }

  bool apply_constraints(const std::vector<Cell>& constrained_next) {
    if (static_cast<int>(constrained_next.size()) != n_) {
      return false;
    }
    for (int i = 0; i < n_; ++i) {
      const Cell target = constrained_next[static_cast<std::size_t>(i)];
      if (target.x < 0) {
        continue;
      }
      if (!map_.is_free(target)) {
        return false;
      }
      if (cur_.pos[static_cast<std::size_t>(i)].manhattan(target) > 1) {
        return false;
      }
      const int tidx = map_.index(target);
      if (occupied_next_[static_cast<std::size_t>(tidx)] != -1) {
        return false;
      }
      const int occ_cur = occupied_cur_[static_cast<std::size_t>(tidx)];
      if (occ_cur != -1 && occ_cur != i && assigned_[static_cast<std::size_t>(occ_cur)] &&
          next_pos_[static_cast<std::size_t>(occ_cur)] == cur_.pos[static_cast<std::size_t>(i)]) {
        return false;
      }
      assigned_[static_cast<std::size_t>(i)] = 1;
      next_pos_[static_cast<std::size_t>(i)] = target;
      occupied_next_[static_cast<std::size_t>(tidx)] = i;
    }
    return true;
  }

  bool run_impl(Config* out, bool constrained) {
    out->epsilon = cur_.epsilon;
    out->priority.resize(static_cast<std::size_t>(n_));

    for (int i = 0; i < n_; ++i) {
      const std::size_t ui = static_cast<std::size_t>(i);
      if (cur_.pos[ui] == dist_tables_[ui].goal()) {
        out->priority[ui] = cur_.epsilon[ui];
      } else {
        out->priority[ui] = cur_.priority[ui] + 1.0;
      }
    }

    std::vector<int> order(static_cast<std::size_t>(n_));
    std::iota(order.begin(), order.end(), 0);
    std::sort(order.begin(), order.end(), [&](int a, int b) {
      const double pa = out->priority[static_cast<std::size_t>(a)];
      const double pb = out->priority[static_cast<std::size_t>(b)];
      if (pa != pb) {
        return pa > pb;
      }
      return a < b;
    });

    for (int i : order) {
      if (!assigned_[static_cast<std::size_t>(i)]) {
        pibt_rec(i, -1);
        if (constrained && constrained_failed_) {
          return false;
        }
      }
    }

    if (constrained && constrained_failed_) {
      return false;
    }

    validate_step_invariants(map_, cur_.pos, next_pos_);
    out->pos = std::move(next_pos_);
    return true;
  }

  Config run() {
    Config out;
    run_impl(&out, false);
    return out;
  }

  Config run_ordered(const std::vector<int>& order) {
    for (int i : order) {
      if (!assigned_[static_cast<std::size_t>(i)]) {
        pibt_rec(i, -1);
      }
    }
    validate_step_invariants(map_, cur_.pos, next_pos_);
    Config out;
    out.pos = std::move(next_pos_);
    return out;
  }

private:
  struct Candidate {
    Cell cell;
    int dist;
    bool occ_by_other;
    std::uint32_t tie;
  };

  bool pibt_rec(int i, int parent) {
    if (stats_ != nullptr) {
      ++stats_->pibt_calls;
    }

    const std::size_t ui = static_cast<std::size_t>(i);
    const Cell cur_i = cur_.pos[ui];

    std::array<Candidate, 5> cands{};
    int num_cands = 0;

    auto add_cand = [&](Cell v) {
      const int idx = map_.index(v);
      const int occ = occupied_cur_[static_cast<std::size_t>(idx)];
      cands[static_cast<std::size_t>(num_cands++)] = Candidate{
          v,
          dist_tables_[ui].dist(v),
          (occ != -1 && occ != i),
          static_cast<std::uint32_t>(rng_()),
      };
    };

    for (const Cell& d : kDirs) {
      const Cell n{cur_i.x + d.x, cur_i.y + d.y};
      if (map_.is_free(n)) {
        add_cand(n);
      }
    }
    add_cand(cur_i);

    // Sort <= 5 candidates via insertion sort (faster than std::sort and avoids GCC -Warray-bounds).
    for (int idx = 1; idx < num_cands; ++idx) {
      const Candidate key = cands[static_cast<std::size_t>(idx)];
      int pos = idx - 1;
      while (pos >= 0) {
        const Candidate& cur_cand = cands[static_cast<std::size_t>(pos)];
        const bool key_before =
            (key.dist != cur_cand.dist)
                ? (key.dist < cur_cand.dist)
                : (key.occ_by_other != cur_cand.occ_by_other ? !key.occ_by_other : (key.tie < cur_cand.tie));
        if (!key_before) {
          break;
        }
        cands[static_cast<std::size_t>(pos + 1)] = cur_cand;
        --pos;
      }
      cands[static_cast<std::size_t>(pos + 1)] = key;
    }

    int swap_j = -1;
    if (use_swap_ && num_cands > 1) {
      swap_j = swap_required_and_possible(
          i, cands[0].cell, map_, dist_tables_, cur_.pos, occupied_cur_);
      if (swap_j != -1) {
        if (stats_ != nullptr) {
          ++stats_->swap_triggers;
        }
        std::reverse(cands.begin(), cands.begin() + num_cands);
      }
    }

    for (int ci = 0; ci < num_cands; ++ci) {
      const Cell v = cands[static_cast<std::size_t>(ci)].cell;
      const int v_idx = map_.index(v);

      // Vertex collision guard
      if (occupied_next_[static_cast<std::size_t>(v_idx)] != -1) {
        continue;
      }
      // Edge / swap conflict guard (with parent or any pre-assigned agent occupying v)
      if (parent != -1 && v == cur_.pos[static_cast<std::size_t>(parent)]) {
        continue;
      }
      const int occ_cur = occupied_cur_[static_cast<std::size_t>(v_idx)];
      if (occ_cur != -1 && occ_cur != i && assigned_[static_cast<std::size_t>(occ_cur)] &&
          next_pos_[static_cast<std::size_t>(occ_cur)] == cur_i) {
        continue;
      }

      // Tentative reservation
      assigned_[ui] = 1;
      next_pos_[ui] = v;
      occupied_next_[static_cast<std::size_t>(v_idx)] = i;

      // Priority inheritance if v is currently occupied by an unassigned agent k != i
      if (occ_cur != -1 && occ_cur != i && !assigned_[static_cast<std::size_t>(occ_cur)]) {
        if (!pibt_rec(occ_cur, i)) {
          // Backtrack: only clear our own reservation on v, never clobber k's self-reservation!
          if (occupied_next_[static_cast<std::size_t>(v_idx)] == i) {
            occupied_next_[static_cast<std::size_t>(v_idx)] = -1;
          }
          assigned_[ui] = 0;
          next_pos_[ui] = Cell{-1, -1};
          if (stats_ != nullptr) {
            ++stats_->backtracks;
          }
          continue;
        }
      }

      // Pull swap partner j into cur_i ONLY if:
      // 1) swap was triggered and agent i succeeded on its first reversed candidate (ci == 0),
      // 2) agent j is still unassigned, and
      // 3) agent i vacated cur_i and cur_i is still unreserved in occupied_next_.
      if (swap_j != -1 && ci == 0 && !assigned_[static_cast<std::size_t>(swap_j)] && v != cur_i) {
        const int cur_i_idx = map_.index(cur_i);
        if (occupied_next_[static_cast<std::size_t>(cur_i_idx)] == -1) {
          assigned_[static_cast<std::size_t>(swap_j)] = 1;
          next_pos_[static_cast<std::size_t>(swap_j)] = cur_i;
          occupied_next_[static_cast<std::size_t>(cur_i_idx)] = swap_j;
          if (stats_ != nullptr) {
            ++stats_->swap_pulls;
          }
        }
      }

      return true;
    }

    // Fallback: stay at cur_i and return INVALID, unless cur_i was already
    // reserved by a pre-assigned constraint (displaced unconstrained agent has no valid move).
    const int cur_i_idx = map_.index(cur_i);
    if (parent == -1 && occupied_next_[static_cast<std::size_t>(cur_i_idx)] != -1) {
      constrained_failed_ = true;
      return false;
    }
    assigned_[ui] = 1;
    next_pos_[ui] = cur_i;
    occupied_next_[static_cast<std::size_t>(cur_i_idx)] = i;
    return false;
  }

  const Map& map_;
  const std::vector<DistTable>& dist_tables_;
  const Config& cur_;
  std::mt19937& rng_;
  bool use_swap_;
  StepStats* stats_;
  int n_;
  bool constrained_failed_ = false;
  std::vector<int> occupied_cur_;
  std::vector<int> occupied_next_;
  std::vector<Cell> next_pos_;
  std::vector<char> assigned_;
};

void validate_pibt_inputs(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const Config& cur) {
  if (map.width <= 0 || map.height <= 0 || static_cast<int>(map.grid.size()) != map.height) {
    throw std::invalid_argument("Invalid Map passed to pibt_step");
  }
  const std::size_t n = cur.pos.size();
  if (n == 0) {
    throw std::invalid_argument("pibt_step requires at least 1 agent");
  }
  if (dist_tables.size() != n || cur.priority.size() != n || cur.epsilon.size() != n) {
    throw std::invalid_argument("Config and dist_tables sizes must match N");
  }
}

void validate_ordered_inputs(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& cur_pos,
    const std::vector<int>& order) {
  if (map.width <= 0 || map.height <= 0 || static_cast<int>(map.grid.size()) != map.height) {
    throw std::invalid_argument("Invalid Map passed to pibt_step_ordered");
  }
  const std::size_t n = cur_pos.size();
  if (n == 0) {
    throw std::invalid_argument("pibt_step_ordered requires at least 1 agent");
  }
  if (dist_tables.size() != n || order.size() != n) {
    throw std::invalid_argument("cur_pos, dist_tables, and order sizes must match N");
  }
  std::vector<char> seen(n, 0);
  for (int idx : order) {
    if (idx < 0 || idx >= static_cast<int>(n) || seen[static_cast<std::size_t>(idx)]) {
      throw std::invalid_argument("order must be a permutation of [0, N)");
    }
    seen[static_cast<std::size_t>(idx)] = 1;
  }
}

}  // namespace

Config make_initial_config(
    const std::vector<Cell>& starts,
    const std::vector<DistTable>& dist_tables,
    bool dist_init) {
  const std::size_t n = starts.size();
  if (n != dist_tables.size()) {
    throw std::invalid_argument("starts and dist_tables sizes must match");
  }
  Config cfg;
  cfg.pos = starts;
  cfg.epsilon.resize(n);
  cfg.priority.resize(n);
  for (std::size_t i = 0; i < n; ++i) {
    // Pairwise-distinct tie-breaker in (0, 1)
    const double eps = static_cast<double>(i + 1) / static_cast<double>(n + 1);
    cfg.epsilon[i] = eps;
    const int d = dist_tables[i].dist(starts[i]);
    const double base = (dist_init && d < DistTable::INF) ? static_cast<double>(d) : 0.0;
    cfg.priority[i] = base + eps;
  }
  return cfg;
}

Config pibt_step(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const Config& cur,
    std::mt19937& rng,
    bool use_swap,
    StepStats* stats) {
  validate_pibt_inputs(map, dist_tables, cur);
  PibtSolverStep step(map, dist_tables, cur, rng, use_swap, stats);
  return step.run();
}

bool pibt_step_constrained(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const Config& cur,
    const std::vector<Cell>& constrained_next,
    std::mt19937& rng,
    Config* out,
    bool use_swap,
    StepStats* stats) {
  if (out == nullptr) {
    throw std::invalid_argument("pibt_step_constrained output pointer must not be null");
  }
  validate_pibt_inputs(map, dist_tables, cur);
  PibtSolverStep step(map, dist_tables, cur, rng, use_swap, stats);
  if (!step.apply_constraints(constrained_next)) {
    return false;
  }
  return step.run_impl(out, true);
}

Config pibt_step_ordered(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& cur_pos,
    const std::vector<int>& order,
    std::mt19937& rng,
    bool use_swap,
    StepStats* stats) {
  validate_ordered_inputs(map, dist_tables, cur_pos, order);
  Config cur;
  cur.pos = cur_pos;
  PibtSolverStep step(map, dist_tables, cur, rng, use_swap, stats);
  return step.run_ordered(order);
}
