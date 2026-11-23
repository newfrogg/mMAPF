#include "assignment.h"
namespace tv3 {
void assign_tasks(const Config& pos,std::vector<Agent>& agents,std::vector<Task>& tasks,DistTable& dist,int t) {
  for(size_t i=0;i<agents.size();++i) {
    auto& a=agents[i];
    if(a.task>=0) {a.goal=tasks[a.task].delivery; continue;}
    int best=-1, d=1000000000;
    for(size_t k=0;k<tasks.size();++k) if(tasks[k].agent<0) {
      int candidate=dist.distance(pos[i],tasks[k].pickup);
      if(candidate<d) {best=static_cast<int>(k);d=candidate;}
    }
    a.goal=best<0?pos[i]:tasks[best].pickup;
    if(best>=0 && d==0) {
      a.task=best; a.goal=tasks[best].delivery; a.age=0;
      tasks[best].agent=static_cast<int>(i); tasks[best].assigned=t;
    }
  }
}
void finish_tasks(const Config& pos,std::vector<Agent>& agents,std::vector<Task>& tasks,int t) {
  for(size_t i=0;i<agents.size();++i) {
    auto& a=agents[i];
    if(a.task>=0 && pos[i]==tasks[a.task].delivery) {
      tasks[a.task].finished=t; a.task=-1; a.age=0;
    }
  }
}
}
