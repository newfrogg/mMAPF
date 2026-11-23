#pragma once
#include "model.h"
namespace tv3 {
class TaskGenerator {
  RNG rng;
  std::vector<int> endpoints;
  double frequency, credit=0;
  int limit, generated=0;
public:
  TaskGenerator(std::vector<int> endpoints, double frequency, int limit, unsigned seed);
  std::vector<Task> release(int timestep);
};
}
