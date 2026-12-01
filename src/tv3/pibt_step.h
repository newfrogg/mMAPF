#pragma once
#include "model.h"
#include "pibt.h"
#include "dist_table.h"

namespace tv3 {
// Builds the default stepper on top of the TV1 PIBT core (A1).
// Owns: tv1::Map (built once via make_map_from_grid), DistTableCache
// (lazy per-goal backward BFS), per-agent DistTable (O(1) swap on new goal).
Stepper make_core_stepper(const ::Map& core_map);
}
