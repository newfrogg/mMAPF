#pragma once
#include "model.h"
namespace tv3 {
// Algorithm 3: ownership starts only upon reaching an unassigned pickup.
void assign_tasks(const Config&, std::vector<Agent>&, std::vector<Task>&, DistTable&, int);
void finish_tasks(const Config&, std::vector<Agent>&, std::vector<Task>&, int);
}
