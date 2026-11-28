#pragma once

#include "map_loader.h"

#include <cstddef>
#include <vector>

struct LNode {
  const LNode* parent = nullptr;
  int who = -1;           
  Cell where{-1, -1};    
  int depth = 0;         

  LNode() = default;
  LNode(const LNode* parent_node, int agent_id, Cell next_cell);
};

void extract_constraints(
    const LNode* node,
    std::size_t num_agents,
    std::vector<Cell>* constrained_next);

bool conflicts_with_ancestors(
    const LNode* parent_node,
    const std::vector<Cell>& cur_pos,
    int agent_id,
    Cell next_cell);
