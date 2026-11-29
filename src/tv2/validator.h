#pragma once

#include "map_loader.h"

#include <vector>

bool validate_trajectory(
    const Map& map,
    const std::vector<Cell>& starts,
    const std::vector<Cell>* goals,
    const std::vector<std::vector<Cell>>& traj);
