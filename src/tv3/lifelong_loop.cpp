#include "lifelong_loop.h"
#include "task_generator.h"
#include "assignment.h"
#include "pibt_step.h"
#include <chrono>
#include <cmath>
namespace tv3 {
Result simulate(const Map& map,const Options& opts,Stepper stepper) {
  using Clock=std::chrono::steady_clock;
  auto begin=Clock::now();
  if(opts.agents<=0 || opts.agents>static_cast<int>(map.parking.size()) || opts.horizon<=0 ||
     !std::isfinite(opts.seconds) || opts.seconds<=0)
    throw std::invalid_argument("invalid agents, horizon, or time limit");
  if(!stepper) {
    ::Map core_map=::make_map_from_grid(map.width,map.height,map.grid);
    stepper=make_core_stepper(core_map);
  }
  RNG rng(opts.seed);
  Config pos=map.parking; std::shuffle(pos.begin(),pos.end(),rng); pos.resize(opts.agents);
  std::vector<Agent> agents(opts.agents);
  std::vector<int> ranks(opts.agents); std::iota(ranks.begin(),ranks.end(),0);
  std::shuffle(ranks.begin(),ranks.end(),rng);
  for(int i=0;i<opts.agents;++i) agents[i].tie=ranks[i];
  DistTable dist(map);
  TaskGenerator generator(map.pickups,opts.frequency,opts.task_num,opts.seed);
  Result out; out.trajectory.push_back(pos);
  out.init_ms=std::chrono::duration<double,std::milli>(Clock::now()-begin).count();
  for(int t=0;t<opts.horizon;++t) {
    if(std::chrono::duration<double>(Clock::now()-begin).count()>=opts.seconds) break;
    auto released=generator.release(t);
    out.tasks.insert(out.tasks.end(),released.begin(),released.end());
    assign_tasks(pos,agents,out.tasks,dist,t);
    for(size_t i=0;i<agents.size();++i)
      agents[i].age=pos[i]==agents[i].goal?0:agents[i].age+1;
    pos=stepper(map,dist,pos,agents,rng);
    out.trajectory.push_back(pos);
    finish_tasks(pos,agents,out.tasks,t+1);
  }
  out.runtime_ms=std::chrono::duration<double,std::milli>(Clock::now()-begin).count();
  out.solved=static_cast<int>(out.trajectory.size())==opts.horizon+1 && out.runtime_ms<=opts.seconds*1000;
  double service=0;
  for(const auto& task:out.tasks) if(task.finished>=0) {++out.completed;service+=task.finished-task.release;}
  out.throughput=double(out.completed)/(out.trajectory.size()-1 ? out.trajectory.size()-1 : 1);
  out.service_time=out.completed?service/out.completed:0;
  return out;
}
}
