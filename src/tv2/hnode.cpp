#include "hnode.h"

#include <algorithm>
#include <cstddef>
#include <numeric>
#include <utility>

namespace {

constexpr double kPriorityStep = 1.0;

}  // namespace

std::vector<int> compute_agent_order(
    const Config& cfg,
    const std::vector<Cell>& goals) {
  const std::size_t n = cfg.pos.size();
  std::vector<double> priority(n);
  for (std::size_t i = 0; i < n; ++i) {
    priority[i] = (cfg.pos[i] == goals[i]) ? cfg.epsilon[i] : (cfg.priority[i] + kPriorityStep);
  }

  std::vector<int> order(n);
  std::iota(order.begin(), order.end(), 0);
  std::sort(order.begin(), order.end(), [&](int a, int b) {
    const double pa = priority[static_cast<std::size_t>(a)];
    const double pb = priority[static_cast<std::size_t>(b)];
    return pa != pb ? pa > pb : a < b;
  });
  return order;
}

HNode::HNode(Config cfg, const std::vector<Cell>& goals, HNode* parent_node)
    : C(std::move(cfg)), parent(parent_node), order(compute_agent_order(C, goals)) {
  lnode_pool.emplace_back();  // root LNode: depth = 0, unconstrained
  tree.push(&lnode_pool.back());
}

const LNode* HNode::get_next_lowlevel_node(
    const Map& map,
    std::mt19937& rng,
    long long* ll_nodes_created) {
  if (tree.empty()) {
    return nullptr;
  }

  const LNode* cur = tree.front();
  tree.pop();

  if (cur->depth < static_cast<int>(C.pos.size())) {
    const int agent = order[static_cast<std::size_t>(cur->depth)];
    const Cell cur_cell = C.pos[static_cast<std::size_t>(agent)];

    std::vector<Cell> cands = map.neighbors(cur_cell);
    cands.push_back(cur_cell);  // wait action
    std::shuffle(cands.begin(), cands.end(), rng);

    for (const Cell& target : cands) {
      if (conflicts_with_ancestors(cur, C.pos, agent, target)) {
        continue;
      }
      lnode_pool.emplace_back(cur, agent, target);
      tree.push(&lnode_pool.back());
      if (ll_nodes_created != nullptr) {
        ++(*ll_nodes_created);
      }
    }
  }

  return cur;
}

void HNode::release_lowlevel_tree() {
  std::queue<const LNode*> empty_q;
  tree.swap(empty_q);
  lnode_pool.clear();
  std::vector<int>().swap(order);
}
