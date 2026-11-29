#pragma once
#include "model.h"
namespace tv3 {
// Local movement adapter, independently implemented from paper Algorithm 1.
// Replace/inject via Stepper once TV1 publishes its interface.
Config pibt_step(const Map&, DistTable&, const Config&, const std::vector<Agent>&, RNG&);
}
