#pragma once

#include "lnode.h"
#include "map_loader.h"
#include "pibt.h"

#include <deque>
#include <queue>
#include <random>
#include <vector>

struct HNode {
  Config C;
  HNode* parent = nullptr;
  std::vector<int> order;

  std::deque<LNode> lnode_pool;
  std::queue<const LNode*> tree;

  HNode(Config cfg, const std::vector<Cell>& goals, HNode* parent_node = nullptr);

  bool tree_empty() const noexcept { return tree.empty(); }

  const LNode* get_next_lowlevel_node(
      const Map& map,
      std::mt19937& rng,
      long long* ll_nodes_created = nullptr);

  void release_lowlevel_tree();
};

std::vector<int> compute_agent_order(
    const Config& cfg,
    const std::vector<Cell>& goals);
