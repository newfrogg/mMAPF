#include "lifelong_loop.h"
#include <nlohmann/json.hpp>
#include <fstream>
#include <iostream>
using nlohmann::json;
int main(int argc,char** argv) {
  try {
    if(argc<2) throw std::invalid_argument("usage: lifelong INSTANCE [--seed N] [--time-limit S]");
    std::ifstream input(argv[1]); json in; input>>in;
    tv3::Options opts;
    opts.agents=in.at("num_agents"); opts.horizon=in.value("max_timestep",500);
    opts.task_num=in.value("task_num",500); opts.seed=in.value("seed",1u);
    opts.frequency=in.value("task_frequency",1.0); opts.seconds=in.value("time_limit_sec",5.0);
    for(int k=2;k<argc;k+=2) {
      if(k+1>=argc) throw std::invalid_argument("missing option value");
      std::string flag=argv[k];
      if(flag=="--seed") opts.seed=std::stoul(argv[k+1]);
      else if(flag=="--time-limit") opts.seconds=std::stod(argv[k+1]);
      else throw std::invalid_argument("unknown option: "+flag);
    }
    tv3::Map map{in.at("width"),in.at("height"),in.at("grid").get<std::vector<std::string>>(),{}, {}};
    if(map.width<=0 || map.height<=0 || static_cast<int>(map.grid.size())!=map.height)
      throw std::invalid_argument("invalid map dimensions");
    for(const auto& row:map.grid) if(static_cast<int>(row.size())!=map.width)
      throw std::invalid_argument("invalid grid row width");
    auto locations=[&](const json& entries,std::vector<int>& dest) {
      for(const auto& p:entries) {
        int x=p.at(0), y=p.at(1);
        if(!map.free(x,y)) throw std::invalid_argument("endpoint is blocked or out of bounds");
        int v=y*map.width+x;
        if(std::find(dest.begin(),dest.end(),v)!=dest.end()) throw std::invalid_argument("duplicate endpoint");
        dest.push_back(v);
      }
    };
    locations(in.at("pickup_locations"),map.pickups);
    locations(in.at("parking_locations"),map.parking);
    auto result=tv3::simulate(map,opts);
    auto coord=[&](int v) {return json::array({v%map.width,v/map.width});};
    json trajectory=json::array(), tasks=json::array();
    for(const auto& cfg:result.trajectory) {
      json frame=json::array(); for(int v:cfg) frame.push_back(coord(v)); trajectory.push_back(frame);
    }
    for(const auto& t:result.tasks) tasks.push_back({{"id",t.id},{"pickup",coord(t.pickup)},
      {"delivery",coord(t.delivery)},{"release",t.release},{"agent",t.agent},
      {"assigned",t.assigned},{"finished",t.finished}});
    json out={{"solved",result.solved},{"runtime_ms",result.runtime_ms},{"init_ms",result.init_ms},
      {"starts",trajectory[0]},{"trajectory",trajectory},{"tasks",tasks},
      {"tasks_finished",result.completed},{"throughput",result.throughput},
      {"service_time",result.completed?json(result.service_time):json(nullptr)}};
    std::cout<<out.dump()<<'\n';
  } catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
}
