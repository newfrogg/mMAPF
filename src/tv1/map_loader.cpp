#include "map_loader.h"

#include <array>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

std::string trim_copy(const std::string& s) {
  std::size_t start = 0;
  while (start < s.size() && (s[start] == ' ' || s[start] == '\t' || s[start] == '\r' || s[start] == '\n')) {
    ++start;
  }
  std::size_t end = s.size();
  while (end > start && (s[end - 1] == ' ' || s[end - 1] == '\t' || s[end - 1] == '\r' || s[end - 1] == '\n')) {
    --end;
  }
  return s.substr(start, end - start);
}

constexpr std::array<Cell, 4> kCardinalDirs = {{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};

}  // namespace

int Map::num_free_cells() const noexcept {
  int count = 0;
  for (int y = 0; y < height; ++y) {
    for (int x = 0; x < width; ++x) {
      if (is_free(x, y)) {
        ++count;
      }
    }
  }
  return count;
}

std::vector<Cell> Map::neighbors(const Cell& c) const {
  std::vector<Cell> out;
  out.reserve(4);
  for (const Cell& d : kCardinalDirs) {
    const int nx = c.x + d.x;
    const int ny = c.y + d.y;
    if (is_free(nx, ny)) {
      out.push_back(Cell{nx, ny});
    }
  }
  return out;
}

int Map::degree(const Cell& c) const noexcept {
  if (!is_free(c)) {
    return 0;
  }
  int deg = 0;
  for (const Cell& d : kCardinalDirs) {
    if (is_free(c.x + d.x, c.y + d.y)) {
      ++deg;
    }
  }
  return deg;
}

Map make_map_from_grid(int width, int height, const std::vector<std::string>& grid) {
  if (width <= 0 || height <= 0) {
    throw std::invalid_argument("Map dimensions must be positive");
  }
  if (static_cast<int>(grid.size()) != height) {
    throw std::invalid_argument("Grid row count does not match map height");
  }
  Map m;
  m.width = width;
  m.height = height;
  m.grid.reserve(static_cast<std::size_t>(height));
  for (int y = 0; y < height; ++y) {
    std::string row = grid[y];
    if (!row.empty() && row.back() == '\r') {
      row.pop_back();
    }
    if (static_cast<int>(row.size()) != width) {
      throw std::invalid_argument("Grid row width does not match map width at row " + std::to_string(y));
    }
    for (int x = 0; x < width; ++x) {
      const char c = row[x];
      if (!Map::is_free_char(c) && !Map::is_blocked_char(c)) {
        throw std::invalid_argument(std::string("Unsupported map character: '") + c + "'");
      }
    }
    m.grid.push_back(std::move(row));
  }
  return m;
}

Map load_map(const std::string& path) {
  std::ifstream ifs(path);
  if (!ifs.is_open()) {
    throw std::runtime_error("Cannot open map file: " + path);
  }

  int width = -1;
  int height = -1;
  bool found_map_marker = false;
  std::string line;

  while (std::getline(ifs, line)) {
    const std::string trimmed = trim_copy(line);
    if (trimmed.empty()) {
      continue;
    }
    if (trimmed == "map") {
      found_map_marker = true;
      break;
    }
    std::istringstream iss(trimmed);
    std::string key;
    iss >> key;
    if (key == "type") {
      // Optional 4th header line (e.g., "type octile")
      continue;
    } else if (key == "height") {
      if (!(iss >> height) || height <= 0) {
        throw std::runtime_error("Invalid height in map file: " + path);
      }
    } else if (key == "width") {
      if (!(iss >> width) || width <= 0) {
        throw std::runtime_error("Invalid width in map file: " + path);
      }
    } else {
      throw std::runtime_error("Unexpected header line in map file: " + trimmed);
    }
  }

  if (!found_map_marker || width <= 0 || height <= 0) {
    throw std::runtime_error("Incomplete MovingAI map header in: " + path);
  }

  std::vector<std::string> grid;
  grid.reserve(static_cast<std::size_t>(height));
  while (static_cast<int>(grid.size()) < height && std::getline(ifs, line)) {
    if (!line.empty() && line.back() == '\r') {
      line.pop_back();
    }
    if (line.empty()) {
      continue;
    }
    grid.push_back(std::move(line));
  }

  if (static_cast<int>(grid.size()) != height) {
    throw std::runtime_error("Map file has fewer rows than declared height: " + path);
  }

  return make_map_from_grid(width, height, grid);
}

std::vector<ScenarioEntry> load_scen(
    const std::string& path,
    int max_agents,
    const Map* expected_map) {
  std::ifstream ifs(path);
  if (!ifs.is_open()) {
    throw std::runtime_error("Cannot open scenario file: " + path);
  }

  std::vector<ScenarioEntry> entries;
  std::string line;
  while (std::getline(ifs, line)) {
    const std::string trimmed = trim_copy(line);
    if (trimmed.empty()) {
      continue;
    }
    if (trimmed.rfind("version", 0) == 0) {
      continue;
    }

    std::istringstream iss(trimmed);
    ScenarioEntry e;
    if (!(iss >> e.bucket >> e.map_name >> e.width >> e.height >> e.start.x >> e.start.y >> e.goal.x >> e.goal.y >> e.optimal_len)) {
      throw std::runtime_error("Invalid 9-column scenario row in " + path + ": " + trimmed);
    }

    if (expected_map != nullptr) {
      if (e.width != expected_map->width || e.height != expected_map->height) {
        throw std::runtime_error("Scenario dimensions mismatch map dimensions in " + path);
      }
      if (!expected_map->is_free(e.start)) {
        throw std::runtime_error("Scenario start is out of bounds or blocked in " + path);
      }
      if (!expected_map->is_free(e.goal)) {
        throw std::runtime_error("Scenario goal is out of bounds or blocked in " + path);
      }
    }

    entries.push_back(std::move(e));
    if (max_agents >= 0 && static_cast<int>(entries.size()) >= max_agents) {
      break;
    }
  }

  if (max_agents >= 0 && static_cast<int>(entries.size()) < max_agents) {
    throw std::runtime_error("Scenario file " + path + " has fewer entries than requested");
  }

  return entries;
}
