#pragma once
#include <algorithm>
#include <functional>
#include <numeric>
#include <queue>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
namespace tv3 {
using Config = std::vector<int>;
using RNG = std::mt19937;
struct Map {
  int width, height;
  std::vector<std::string> grid;
  std::vector<int> pickups, parking;
  bool free(int x, int y) const {
    return x >= 0 && y >= 0 && x < width && y < height && grid[y][x] == '.';
  }
  std::vector<int> neighbors(int v) const {
    std::vector<int> out;
    int x=v%width, y=v/width;
    for (auto [dx,dy] : std::vector<std::pair<int,int>>{{1,0},{-1,0},{0,1},{0,-1}})
      if (free(x+dx,y+dy)) out.push_back((y+dy)*width+x+dx);
    return out;
  }
};
class DistTable {
  const Map& map;
  std::unordered_map<int, std::vector<int>> cache;
public:
  explicit DistTable(const Map& m): map(m) {}
  int distance(int from, int goal) {
    auto it=cache.find(goal);
    if(it==cache.end()) {
      std::vector<int> d(map.width*map.height, 1000000000);
      std::queue<int> q; q.push(goal); d[goal]=0;
      while(!q.empty()) {
        int v=q.front(); q.pop();
        for(int u:map.neighbors(v)) if(d[u]>d[v]+1) {d[u]=d[v]+1; q.push(u);}
      }
      it=cache.emplace(goal,std::move(d)).first;
    }
    return it->second.at(from);
  }
};
struct Task {
  int id, pickup, delivery, release;
  int agent=-1, assigned=-1, finished=-1;
};
struct Agent { int task=-1, goal=-1, age=0, tie=0; };
using Stepper = std::function<Config(const Map&, DistTable&, const Config&,
                                    const std::vector<Agent>&, RNG&)>;
}
