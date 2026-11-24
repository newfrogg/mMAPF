#include "dist_table.h"

#include <array>
#include <queue>
#include <stdexcept>
#include <utility>

namespace {

constexpr std::array<Cell, 4> kDirs = {{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};

std::shared_ptr<const std::vector<int>> compute_backward_bfs(const Map& map, Cell goal) {
  const int total = map.num_cells();
  if (total <= 0) {
    throw std::invalid_argument("Cannot build DistTable on empty map");
  }

  auto dists = std::make_shared<std::vector<int>>(static_cast<std::size_t>(total), DistTable::INF);
  if (!map.is_free(goal)) {
    return dists;
  }

  std::queue<int> q;
  const int goal_idx = map.index(goal);
  (*dists)[static_cast<std::size_t>(goal_idx)] = 0;
  q.push(goal_idx);

  while (!q.empty()) {
    const int cur_idx = q.front();
    q.pop();
    const int cur_d = (*dists)[static_cast<std::size_t>(cur_idx)];
    const Cell cur = map.cell_from_index(cur_idx);

    for (const Cell& d : kDirs) {
      const int nx = cur.x + d.x;
      const int ny = cur.y + d.y;
      if (!map.is_free(nx, ny)) {
        continue;
      }
      const int nidx = map.index(nx, ny);
      if ((*dists)[static_cast<std::size_t>(nidx)] == DistTable::INF) {
        (*dists)[static_cast<std::size_t>(nidx)] = cur_d + 1;
        q.push(nidx);
      }
    }
  }

  return dists;
}

}  // namespace

DistTable::DistTable(const Map& map, Cell goal)
    : width_(map.width),
      height_(map.height),
      goal_(goal),
      table_(compute_backward_bfs(map, goal)) {}

DistTable::DistTable(const Map& map, Cell goal, std::shared_ptr<const std::vector<int>> table)
    : width_(map.width),
      height_(map.height),
      goal_(goal),
      table_(std::move(table)) {
  if (!table_ || static_cast<int>(table_->size()) != map.num_cells()) {
    throw std::invalid_argument("DistTable buffer size does not match map size");
  }
}

int DistTable::dist(Cell c) const noexcept {
  if (!table_ || c.x < 0 || c.x >= width_ || c.y < 0 || c.y >= height_) {
    return INF;
  }
  return (*table_)[static_cast<std::size_t>(c.y * width_ + c.x)];
}

DistTableCache::DistTableCache(const Map& map) : map_(map) {}

DistTable DistTableCache::get(Cell goal) {
  const std::uint64_t k = key_of(goal);
  auto it = cache_.find(k);
  if (it != cache_.end()) {
    return DistTable(map_, goal, it->second);
  }
  auto table = compute_backward_bfs(map_, goal);
  cache_.emplace(k, table);
  return DistTable(map_, goal, std::move(table));
}

bool DistTableCache::contains(Cell goal) const noexcept {
  return cache_.find(key_of(goal)) != cache_.end();
}

std::vector<DistTable> build_dist_tables(
    const Map& map,
    const std::vector<Cell>& goals,
    DistTableCache* cache) {
  std::vector<DistTable> tables;
  tables.reserve(goals.size());
  if (cache != nullptr) {
    for (const Cell& g : goals) {
      tables.push_back(cache->get(g));
    }
  } else {
    DistTableCache local_cache(map);
    for (const Cell& g : goals) {
      tables.push_back(local_cache.get(g));
    }
  }
  return tables;
}
