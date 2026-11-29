#pragma once

#include "map_loader.h"

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

enum class HashAlgorithm {
  Zobrist,
  BoostCombine,
  Fnv1a,
  PolyRolling,
};

HashAlgorithm parse_hash_algorithm(std::string s);

struct Hasher {
  HashAlgorithm algo_ = HashAlgorithm::Zobrist;
  int width_ = 0;
  std::size_t num_cells_ = 0;
  std::size_t num_agents_ = 0;
  std::shared_ptr<const std::vector<std::uint64_t>> table_;

  Hasher() = default;
  Hasher(
      const Map& map,
      std::size_t num_agents,
      std::uint64_t seed = 0,
      const std::string& algo_name = "zobrist");

  std::size_t hash(const std::vector<Cell>& pos) const;

  std::size_t operator()(const std::vector<Cell>& pos) const {
    return hash(pos);
  }

  std::size_t operator()(const std::vector<Cell>* pos) const {
    return hash(*pos);
  }

  template <typename NodeT>
  std::size_t operator()(const NodeT* H) const {
    return hash(H->C.pos);
  }
};

struct PosPtrEqual {
  bool operator()(const std::vector<Cell>* a, const std::vector<Cell>* b) const {
    return *a == *b;
  }
};

struct HNodeEqual {
  template <typename NodeT>
  bool operator()(const NodeT* a, const NodeT* b) const {
    return a->C.pos == b->C.pos;
  }
};
