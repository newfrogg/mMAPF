#include "dist_table.h"
#include "json_io.h"
#include "lacam.h"
#include "map_loader.h"
#include "pibt.h"
#include "validator.h"

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <optional>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {

constexpr double kMsPerSec = 1000.0;
constexpr long long kUnsolvedCost = -1;
constexpr bool kDefaultUseSwap = true;
constexpr bool kDefaultDistInit = true;
constexpr const char* kDefaultHashAlgo = "zobrist";

void print_usage(std::ostream& os) {
  os << "Usage: lacam <instance.json> [--seed <int>] [--time-limit <sec>] "
        "[--swap on|off] [--hash zobrist|boost|fnv1a|poly] [--profile]\n";
}

bool parse_on_off(const std::string& val, const std::string& flag) {
  if (val == "on" || val == "1" || val == "true") return true;
  if (val == "off" || val == "0" || val == "false") return false;
  throw std::invalid_argument("Invalid value for " + flag + ": '" + val + "' (expected on|off)");
}

long long compute_lower_bound(
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& starts) {
  long long lb = 0;
  for (std::size_t i = 0; i < starts.size(); ++i) {
    const int d = dist_tables[i].dist(starts[i]);
    if (d >= DistTable::INF) {
      return kUnsolvedCost;
    }
    lb += d;
  }
  return lb;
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
    mk = std::max(mk, arrival);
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
    bool use_swap = kDefaultUseSwap;
    std::string hash_algo = kDefaultHashAlgo;
    bool print_profile = false;

    for (int i = 1; i < argc; ++i) {
      const std::string arg = argv[i];
      if (arg == "-h" || arg == "--help") {
        print_usage(std::cout);
        return 0;
      } else if (arg == "--seed") {
        if (i + 1 >= argc) throw std::invalid_argument("--seed requires an integer argument");
        std::size_t idx = 0;
        const std::string val = argv[++i];
        const long long s = std::stoll(val, &idx);
        if (idx != val.size()) throw std::invalid_argument("Invalid integer for --seed: " + val);
        cli_seed = static_cast<std::int64_t>(s);
      } else if (arg == "--time-limit") {
        if (i + 1 >= argc) throw std::invalid_argument("--time-limit requires a numeric argument");
        std::size_t idx = 0;
        const std::string val = argv[++i];
        const double tl = std::stod(val, &idx);
        if (idx != val.size() || tl <= 0.0) {
          throw std::invalid_argument("Invalid positive number for --time-limit: " + val);
        }
        cli_time_limit = tl;
      } else if (arg == "--swap") {
        if (i + 1 >= argc) throw std::invalid_argument("--swap requires on|off");
        use_swap = parse_on_off(argv[++i], "--swap");
      } else if (arg == "--hash") {
        if (i + 1 >= argc) throw std::invalid_argument("--hash requires an algorithm name");
        hash_algo = argv[++i];
      } else if (arg == "--profile") {
        print_profile = true;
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

    using Clock = LacamProfiler::Clock;
    const auto t_total_start = Clock::now();

    // Init phase: Map + DistTable (Backward BFS) + Lower bound
    const auto t_init_start = Clock::now();
    const Map map = make_map_from_grid(inst.width, inst.height, inst.grid);
    DistTableCache cache(map);
    const std::vector<DistTable> dist_tables = build_dist_tables(map, inst.goals, &cache);
    const long long lower_bound = compute_lower_bound(dist_tables, inst.starts);
    const double init_ms = LacamProfiler::elapsed_ms(t_init_start, Clock::now());

    // Search phase: LaCAM v1
    LacamOptions opts;
    opts.seed = seed;
    opts.time_limit_sec = std::max(0.0, time_limit_sec - init_ms / kMsPerSec);
    opts.use_swap = use_swap;
    opts.dist_init = kDefaultDistInit;
    opts.hash_algo = hash_algo;

    const auto t_search_start = Clock::now();
    LacamResult res = solve_lacam(map, dist_tables, inst.starts, inst.goals, opts);
    const auto t_search_end = Clock::now();

    SolverOutput out;
    out.lower_bound = lower_bound;
    out.init_ms = init_ms;
    out.runtime_ms = LacamProfiler::elapsed_ms(t_search_start, t_search_end);
    out.total_ms = LacamProfiler::elapsed_ms(t_total_start, t_search_end);
    out.search_iterations = res.search_iterations;
    out.hl_nodes = res.hl_nodes;
    out.ll_nodes = res.ll_nodes;
    out.swap_triggers = res.pibt_stats.swap_triggers;
    out.swap_pulls = res.pibt_stats.swap_pulls;
    out.backtracks = res.pibt_stats.backtracks;

    res.profiler.bfs_ms = init_ms;
    res.profiler.total_ms = out.total_ms;
    out.profile_ms = res.profiler.to_profile_ms();

    if (res.solved && validate_trajectory(map, inst.starts, &inst.goals, res.trajectory)) {
      out.solved = true;
      out.trajectory = std::move(res.trajectory);
      const auto [soc, mk] = compute_soc_makespan(out.trajectory);
      out.sum_of_costs = soc;
      out.makespan = mk;
    } else {
      out.solved = false;
      out.sum_of_costs = kUnsolvedCost;
      out.makespan = kUnsolvedCost;
    }

    if (print_profile) {
      std::cerr << res.profiler.format_summary();
    }

    std::cout << serialize_solver_output(out) << "\n";
    return 0;
  } catch (const std::exception& e) {
    std::cerr << "[tv2_lacam ERROR] " << e.what() << "\n";
    return 1;
  }
}
