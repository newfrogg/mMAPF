#include "task_generator.h"
#include <cmath>
namespace tv3 {
TaskGenerator::TaskGenerator(std::vector<int> e,double f,int n,unsigned seed)
 :rng(seed),endpoints(std::move(e)),frequency(f),limit(n) {
  if(endpoints.size()<2 || !std::isfinite(f) || f<0 || n<0)
    throw std::invalid_argument("need two task endpoints, finite nonnegative frequency and task count");
}
std::vector<Task> TaskGenerator::release(int t) {
  std::vector<Task> out;
  credit+=frequency;
  while(credit+1e-12>=1 && generated<limit) {
    credit-=1;
    int a=static_cast<int>(rng()%endpoints.size());
    int b=static_cast<int>(rng()%(endpoints.size()-1));
    if(b>=a) ++b;
    out.push_back({generated++,endpoints[a],endpoints[b],t});
  }
  return out;
}
}
