#include "pibt_step.h"

#include <algorithm>
#include <memory>
#include <numeric>
#include <vector>

namespace tv3 {
Stepper make_core_stepper(const ::Map& core_map) {
  auto map_ptr = std::make_shared<::Map>(core_map);
  auto cache = std::make_shared<::DistTableCache>(*map_ptr);
  auto tables = std::make_shared<std::vector<::DistTable>>();
  return [map_ptr, cache, tables](const Map& map, DistTable&, const Config& cur,
                                  const std::vector<Agent>& agents, RNG& rng) -> Config {
    const int n = static_cast<int>(cur.size());
    if (static_cast<int>(tables->size()) != n) {
      tables->assign(n, ::DistTable{});
    }

    // 1) POLICY — Algorithm 3 (task-assigned > free -> age descending -> tie)
    std::vector<int> order(n);
    std::iota(order.begin(), order.end(), 0);
    std::shuffle(order.begin(), order.end(), rng);
    std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
      if ((agents[a].task >= 0) != (agents[b].task >= 0)) {
        return agents[a].task >= 0;
      }
      return agents[a].age != agents[b].age
                 ? agents[a].age > agents[b].age
                 : agents[a].tie > agents[b].tie;
    });

    // 2) Convert flat cells -> ::Cell and swap per-agent DistTable on goal change
    std::vector<::Cell> cur_cells(n);
    for (int i = 0; i < n; ++i) {
      cur_cells[i] = ::Cell{cur[i] % map.width, cur[i] / map.width};
      ::Cell goal{agents[i].goal % map.width, agents[i].goal / map.width};
      if (!(*tables)[i].valid() || !((*tables)[i].goal() == goal)) {
        (*tables)[i] = cache->get(goal);
      }
    }

    // 3) MECHANISM — shared TV1 PIBT core (ordered, no swap for Alg. 3)
    ::Config next = ::pibt_step_ordered(*map_ptr, *tables, cur_cells, order, rng);

    // 4) Convert ::Cell -> flat cells for lifelong_loop
    Config out(n);
    for (int i = 0; i < n; ++i) {
      out[i] = next.pos[i].y * map.width + next.pos[i].x;
    }
    return out;
  };
}
}  // namespace tv3
