#include "dist_table.h"
#include "json_io.h"
#include "map_loader.h"
#include "pibt.h"

#include <chrono>
#include <cstdint>
#include <iostream>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

void print_usage(std::ostream& os) {
  os << "Usage: pibt <instance.json> [--seed <int>] [--time-limit <sec>] "
        "[--swap on|off] [--dist-init on|off]\n";
}

bool parse_on_off(const std::string& val, const std::string& flag) {
  if (val == "on" || val == "1" || val == "true") return true;
  if (val == "off" || val == "0" || val == "false") return false;
  throw std::invalid_argument("Invalid value for " + flag + ": '" + val + "' (expected on|off)");
}

bool all_at_goal(const std::vector<Cell>& pos, const std::vector<Cell>& goals) {
  for (std::size_t i = 0; i < pos.size(); ++i) {
    if (pos[i] != goals[i]) {
      return false;
    }
  }
  return true;
}

std::pair<long long, long long> compute_soc_makespan(const std::vector<std::vector<Cell>>& traj) {
  if (traj.empty()) {
    return {0, 0};
  }
  const std::size_t n = traj[0].size();
  const std::size_t t_final = traj.size() - 1;
  long long soc = 0;
  long long mk = 0;
  for (std::size_t i = 0; i < n; ++i) {
    long long arrival = 0;
    for (std::size_t t = t_final; t >= 1; --t) {
      if (traj[t][i] != traj[t - 1][i]) {
        arrival = static_cast<long long>(t);
        break;
      }
    }
    soc += arrival;
    if (arrival > mk) {
      mk = arrival;
    }
  }
  return {soc, mk};
}

}  // namespace

int main(int argc, char** argv) {
  try {
    if (argc < 2) {
      print_usage(std::cerr);
      return 1;
    }

    std::string instance_path;
    std::optional<std::int64_t> cli_seed;
    std::optional<double> cli_time_limit;
    bool use_swap = true;       // Default --swap on (matches benchmarks/config.yaml tv1_pibt)
    bool use_dist_init = true;  // Default --dist-init on

    for (int i = 1; i < argc; ++i) {
      const std::string arg = argv[i];
      if (arg == "-h" || arg == "--help") {
        print_usage(std::cout);
        return 0;
      } else if (arg == "--seed") {
        if (i + 1 >= argc) {
          throw std::invalid_argument("--seed requires an integer argument");
        }
        std::size_t idx = 0;
        const std::string val = argv[++i];
        const long long s = std::stoll(val, &idx);
        if (idx != val.size()) {
          throw std::invalid_argument("Invalid integer for --seed: " + val);
        }
        cli_seed = static_cast<std::int64_t>(s);
      } else if (arg == "--time-limit") {
        if (i + 1 >= argc) {
          throw std::invalid_argument("--time-limit requires a numeric argument");
        }
        std::size_t idx = 0;
        const std::string val = argv[++i];
        const double tl = std::stod(val, &idx);
        if (idx != val.size() || tl <= 0.0) {
          throw std::invalid_argument("Invalid positive number for --time-limit: " + val);
        }
        cli_time_limit = tl;
      } else if (arg == "--swap") {
        if (i + 1 >= argc) {
          throw std::invalid_argument("--swap requires on|off");
        }
        use_swap = parse_on_off(argv[++i], "--swap");
      } else if (arg == "--dist-init") {
        if (i + 1 >= argc) {
          throw std::invalid_argument("--dist-init requires on|off");
        }
        use_dist_init = parse_on_off(argv[++i], "--dist-init");
      } else if (!arg.empty() && arg[0] == '-') {
        throw std::invalid_argument("Unknown flag: " + arg);
      } else if (instance_path.empty()) {
        instance_path = arg;
      } else {
        throw std::invalid_argument("Unexpected positional argument: " + arg);
      }
    }

    if (instance_path.empty()) {
      throw std::invalid_argument("Missing <instance.json> path");
    }

    const InstanceData inst = load_instance_json_file(instance_path);
    const std::int64_t seed = cli_seed.value_or(inst.seed);
    const double time_limit_sec = cli_time_limit.value_or(inst.time_limit_sec);

    using Clock = std::chrono::steady_clock;
    const auto t_total_start = Clock::now();

    // Init phase: Map + DistTable + Config init
    const auto t_init_start = Clock::now();
    const Map map = make_map_from_grid(inst.width, inst.height, inst.grid);
    DistTableCache cache(map);
    const std::vector<DistTable> dist_tables = build_dist_tables(map, inst.goals, &cache);

    long long lower_bound = 0;
    bool lb_reachable = true;
    for (std::size_t i = 0; i < inst.starts.size(); ++i) {
      const int d = dist_tables[i].dist(inst.starts[i]);
      if (d >= DistTable::INF) {
        lb_reachable = false;
      } else {
        lower_bound += d;
      }
    }
    if (!lb_reachable) {
      lower_bound = -1;
    }

    Config cur = make_initial_config(inst.starts, dist_tables, use_dist_init);
    std::mt19937 rng(static_cast<std::uint32_t>(seed));
    const auto t_init_end = Clock::now();

    // PIBT planning loop
    const auto t_loop_start = Clock::now();
    SolverOutput out;
    out.lower_bound = lower_bound;
    out.trajectory.push_back(cur.pos);

    StepStats stats;
    for (int t = 0; t <= inst.max_timestep; ++t) {
      if (all_at_goal(cur.pos, inst.goals)) {
        out.solved = true;
        break;
      }
      if (t >= inst.max_timestep) {
        out.solved = false;
        break;
      }
      const double elapsed_sec = std::chrono::duration<double>(Clock::now() - t_total_start).count();
      if (elapsed_sec >= time_limit_sec) {
        out.solved = false;
        break;
      }

      cur = pibt_step(map, dist_tables, cur, rng, use_swap, &stats);
      out.trajectory.push_back(cur.pos);
      ++out.search_iterations;
    }
    const auto t_loop_end = Clock::now();

    out.init_ms = std::chrono::duration<double, std::milli>(t_init_end - t_init_start).count();
    out.runtime_ms = std::chrono::duration<double, std::milli>(t_loop_end - t_loop_start).count();
    out.total_ms = std::chrono::duration<double, std::milli>(t_loop_end - t_total_start).count();
    out.ll_nodes = stats.pibt_calls;
    out.swap_triggers = stats.swap_triggers;
    out.swap_pulls = stats.swap_pulls;
    out.backtracks = stats.backtracks;
    out.profile_ms = ProfileMs{out.init_ms, out.runtime_ms, 0.0, 0.0};

    if (out.solved) {
      const auto [soc, mk] = compute_soc_makespan(out.trajectory);
      out.sum_of_costs = soc;
      out.makespan = mk;
    } else {
      out.sum_of_costs = -1;
      out.makespan = -1;
    }

    std::cout << serialize_solver_output(out) << "\n";
    return 0;
  } catch (const std::exception& e) {
    std::cerr << "[tv1_pibt ERROR] " << e.what() << "\n";
    return 1;
  }
}
