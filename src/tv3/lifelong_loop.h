#pragma once
#include "model.h"
namespace tv3 {
struct Options { int agents=10, horizon=500, task_num=500; unsigned seed=1; double frequency=1, seconds=5; };
struct Result {
  std::vector<Config> trajectory;
  std::vector<Task> tasks;
  bool solved=false;
  int completed=0;
  double runtime_ms=0, init_ms=0, throughput=0, service_time=0;
};
Result simulate(const Map&,const Options&,Stepper stepper={});
}
