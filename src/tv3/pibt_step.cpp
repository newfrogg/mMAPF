#include "pibt_step.h"
namespace tv3 {
Config pibt_step(const Map& map,DistTable& dist,const Config& cur,const std::vector<Agent>& agents,RNG& rng) {
  int n=static_cast<int>(cur.size());
  Config next(n,-1), occupied(map.width*map.height,-1), reserved(occupied);
  for(int i=0;i<n;++i) occupied[cur[i]]=i;
  std::vector<int> order(n); std::iota(order.begin(),order.end(),0);
  std::shuffle(order.begin(),order.end(),rng);
  std::stable_sort(order.begin(),order.end(),[&](int a,int b) {
    if((agents[a].task>=0)!=(agents[b].task>=0)) return agents[a].task>=0;
    return agents[a].age!=agents[b].age ? agents[a].age>agents[b].age : agents[a].tie>agents[b].tie;
  });
  std::function<bool(int,int)> plan=[&](int i,int parent) {
    auto candidates=map.neighbors(cur[i]); candidates.push_back(cur[i]);
    std::shuffle(candidates.begin(),candidates.end(),rng);
    std::stable_sort(candidates.begin(),candidates.end(),[&](int a,int b) {
      int da=dist.distance(a,agents[i].goal),db=dist.distance(b,agents[i].goal);
      return da!=db?da<db:(occupied[a]<0 && occupied[b]>=0);
    });
    for(int v:candidates) {
      if(reserved[v]>=0 || (parent>=0 && v==cur[parent])) continue;
      int j=occupied[v];
      if(j>=0 && j!=i && next[j]==cur[i]) continue;
      next[i]=v; reserved[v]=i;
      if(j>=0 && next[j]<0 && !plan(j,i)) {
        if(reserved[v]==i) reserved[v]=-1;
        next[i]=-1; continue;
      }
      return true;
    }
    next[i]=cur[i]; reserved[cur[i]]=i;
    return false;
  };
  for(int i:order) if(next[i]<0) plan(i,-1);
  return next;
}
}
