#include "lifelong_loop.h"
#include "task_generator.h"
#include "assignment.h"
#include <iostream>
#define CHECK(x) do { if(!(x)) throw std::runtime_error(#x); } while(false)
using namespace tv3;
void valid(const Map& m,const std::vector<Config>& trajectory) {
  for(size_t t=0;t<trajectory.size();++t) {
    auto cfg=trajectory[t]; auto sorted=cfg; std::sort(sorted.begin(),sorted.end());
    CHECK(std::adjacent_find(sorted.begin(),sorted.end())==sorted.end());
    for(size_t i=0;i<cfg.size();++i) {
      CHECK(m.free(cfg[i]%m.width,cfg[i]/m.width));
      if(!t) continue;
      int prev=trajectory[t-1][i];
      CHECK(std::abs(prev%m.width-cfg[i]%m.width)+std::abs(prev/m.width-cfg[i]/m.width)<=1);
      for(size_t j=0;j<i;++j) CHECK(!(prev==cfg[j] && trajectory[t-1][j]==cfg[i]));
    }
  }
}
int main() {
  TaskGenerator a({0,1,2},0.5,10,7), b({0,1,2},0.5,10,7);
  int count=0;
  for(int t=0;t<30;++t) {
    auto x=a.release(t),y=b.release(t); CHECK(x.size()==y.size());
    count+=static_cast<int>(x.size()); CHECK(count==std::min(10,(t+1)/2));
    for(size_t k=0;k<x.size();++k) {
      CHECK(x[k].pickup==y[k].pickup && x[k].delivery==y[k].delivery);
      CHECK(x[k].pickup!=x[k].delivery && x[k].release==t);
    }
  }
  TaskGenerator many({0,1},2.5,9,1); CHECK(many.release(0).size()==2); CHECK(many.release(1).size()==3);
  Map m{4,4,{"....","....","....","...."},{0,3,12,15},{1,2,4,5,6,7,8,9,10,11,13,14}};
  DistTable dist(m);
  std::vector<Agent> agents(2); std::vector<Task> tasks{{0,0,15,0}};
  assign_tasks({0,1},agents,tasks,dist,0);
  CHECK(agents[0].task==0 && agents[1].task==-1 && tasks[0].agent==0);
  for(unsigned seed=1;seed<=20;++seed) {
    Options opts; opts.agents=8; opts.seed=seed; opts.seconds=5;
    auto r=simulate(m,opts); CHECK(r.solved && r.completed>0); valid(m,r.trajectory);
    int done=0; double service=0;
    for(auto task:r.tasks) {
      if(task.agent>=0) CHECK(r.trajectory[task.assigned][task.agent]==task.pickup);
      if(task.finished<0) continue;
      CHECK(r.trajectory[task.finished][task.agent]==task.delivery);
      ++done; service+=task.finished-task.release;
    }
    CHECK(done==r.completed && r.throughput==done/500.0 && r.service_time==service/done);
    auto repeat=simulate(m,opts); CHECK(r.trajectory==repeat.trajectory);
  }
  // Narrow graph: backtracking must preserve safety even without reachability guarantees.
  Map line{3,1,{"..."},{0,2},{0,2}};
  Options opts; opts.agents=2; opts.horizon=20;
  auto r=simulate(line,opts); valid(line,r.trajectory);
  std::cout<<"TaskGenerator, Assignment, Metrics, Collision-free passed\n";
}
