#pragma once

#include "map_loader.h"

#include <cstddef>
#include <cstdint>
#include <memory>
#include <unordered_map>
#include <vector>

class DistTable {
public:
  static constexpr int INF = 1000000000;

  DistTable() = default;
  DistTable(const Map& map, Cell goal);
  DistTable(const Map& map, Cell goal, std::shared_ptr<const std::vector<int>> table);

  int dist(Cell c) const noexcept;
  int dist(int x, int y) const noexcept { return dist(Cell{x, y}); }

  Cell goal() const noexcept { return goal_; }
  int width() const noexcept { return width_; }
  int height() const noexcept { return height_; }
  bool valid() const noexcept { return table_ != nullptr; }

private:
  int width_ = 0;
  int height_ = 0;
  Cell goal_{};
  std::shared_ptr<const std::vector<int>> table_;
};

class DistTableCache {
public:
  explicit DistTableCache(const Map& map);

  // Returns an O(1)-copyable DistTable backed by shared_ptr, computing backward BFS once per goal.
  DistTable get(Cell goal);

  bool contains(Cell goal) const noexcept;
  std::size_t size() const noexcept { return cache_.size(); }
  void clear() noexcept { cache_.clear(); }

private:
  static std::uint64_t key_of(Cell goal) noexcept {
    return (static_cast<std::uint64_t>(static_cast<std::uint32_t>(goal.y)) << 32) |
           static_cast<std::uint64_t>(static_cast<std::uint32_t>(goal.x));
  }

  const Map& map_;
  std::unordered_map<std::uint64_t, std::shared_ptr<const std::vector<int>>> cache_;
};

std::vector<DistTable> build_dist_tables(
    const Map& map,
    const std::vector<Cell>& goals,
    DistTableCache* cache = nullptr);
