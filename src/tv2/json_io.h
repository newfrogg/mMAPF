#pragma once

#include "map_loader.h"

#include <cstdint>
#include <string>
#include <vector>

struct InstanceData {
  std::string map_path;
  int width = 0;
  int height = 0;
  std::vector<std::string> grid;
  std::vector<Cell> starts;
  std::vector<Cell> goals;
  std::int64_t seed = 0;
  double time_limit_sec = 10.0;
  int max_timestep = -1;
};

struct ProfileMs {
  double bfs = 0.0;
  double pibt = 0.0;
  double hash = 0.0;
  double rewire = 0.0;
};

struct SolverOutput {
  bool solved = false;
  double runtime_ms = 0.0;
  double init_ms = 0.0;
  double total_ms = 0.0;
  long long sum_of_costs = -1;
  long long makespan = -1;
  long long lower_bound = -1;
  long long search_iterations = 0;
  long long hl_nodes = 0;
  long long ll_nodes = 0;
  long long swap_triggers = 0;
  long long swap_pulls = 0;
  long long backtracks = 0;
  ProfileMs profile_ms;
  std::vector<std::vector<Cell>> trajectory;
};

InstanceData parse_instance_json(const std::string& json_text);
InstanceData load_instance_json_file(const std::string& path);
std::string serialize_solver_output(const SolverOutput& out);
