#include "lnode.h"

namespace {

constexpr Cell kUnconstrainedCell{-1, -1};

}  // namespace

LNode::LNode(const LNode* parent_node, int agent_id, Cell next_cell)
    : parent(parent_node),
      who(agent_id),
      where(next_cell),
      depth(parent_node != nullptr ? parent_node->depth + 1 : 1) {}

void extract_constraints(
    const LNode* node,
    std::size_t num_agents,
    std::vector<Cell>* constrained_next) {
  constrained_next->assign(num_agents, kUnconstrainedCell);
  for (const LNode* cur = node; cur != nullptr && cur->who >= 0; cur = cur->parent) {
    (*constrained_next)[static_cast<std::size_t>(cur->who)] = cur->where;
  }
}

bool conflicts_with_ancestors(
    const LNode* parent_node,
    const std::vector<Cell>& cur_pos,
    int agent_id,
    Cell next_cell) {
  const Cell cur_cell = cur_pos[static_cast<std::size_t>(agent_id)];
  for (const LNode* anc = parent_node; anc != nullptr && anc->who >= 0; anc = anc->parent) {
    const Cell anc_cur = cur_pos[static_cast<std::size_t>(anc->who)];
    if (anc->where == next_cell) return true;                          
    if (next_cell == anc_cur && anc->where == cur_cell) return true;   
  }
  return false;
}
