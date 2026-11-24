#pragma once

#include <cmath>
#include <cstddef>
#include <string>
#include <vector>

struct Cell {
  int x = 0;
  int y = 0;

  bool operator==(const Cell& other) const noexcept {
    return x == other.x && y == other.y;
  }

  bool operator!=(const Cell& other) const noexcept {
    return !(*this == other);
  }

  bool operator<(const Cell& other) const noexcept {
    return y != other.y ? y < other.y : x < other.x;
  }

  int manhattan(const Cell& other) const noexcept {
    return std::abs(x - other.x) + std::abs(y - other.y);
  }
};

struct CellHash {
  std::size_t operator()(const Cell& c) const noexcept {
    const std::size_t ux = static_cast<std::size_t>(static_cast<unsigned int>(c.x));
    const std::size_t uy = static_cast<std::size_t>(static_cast<unsigned int>(c.y));
    return (uy << 32) ^ ux;
  }
};

struct Map {
  int width = 0;
  int height = 0;
  std::vector<std::string> grid;  // grid[y][x], (x, y) = (col, row)

  static bool is_free_char(char c) noexcept {
    return c == '.' || c == 'G' || c == 'S';
  }

  static bool is_blocked_char(char c) noexcept {
    return c == '@' || c == 'T' || c == '#' || c == 'O' || c == 'W';
  }

  bool in_bounds(int x, int y) const noexcept {
    return x >= 0 && x < width && y >= 0 && y < height;
  }

  bool in_bounds(const Cell& c) const noexcept {
    return in_bounds(c.x, c.y);
  }

  bool is_free(int x, int y) const noexcept {
    return in_bounds(x, y) && is_free_char(grid[y][x]);
  }

  bool is_free(const Cell& c) const noexcept {
    return is_free(c.x, c.y);
  }

  int index(int x, int y) const noexcept {
    return y * width + x;
  }

  int index(const Cell& c) const noexcept {
    return c.y * width + c.x;
  }

  Cell cell_from_index(int idx) const noexcept {
    return Cell{idx % width, idx / width};
  }

  int num_cells() const noexcept {
    return width * height;
  }

  int num_free_cells() const noexcept;

  std::vector<Cell> neighbors(const Cell& c) const;
  int degree(const Cell& c) const noexcept;
};

struct ScenarioEntry {
  int bucket = 0;
  std::string map_name;
  int width = 0;
  int height = 0;
  Cell start;
  Cell goal;
  double optimal_len = 0.0;
};

Map load_map(const std::string& path);
Map make_map_from_grid(int width, int height, const std::vector<std::string>& grid);
std::vector<ScenarioEntry> load_scen(
    const std::string& path,
    int max_agents = -1,
    const Map* expected_map = nullptr);
