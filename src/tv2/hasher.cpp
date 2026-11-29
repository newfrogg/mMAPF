#include "hasher.h"

#include <algorithm>
#include <cctype>
#include <random>
#include <stdexcept>
#include <utility>

namespace {

constexpr std::uint64_t kBoostGoldenRatio = 0x9e3779b97f4a7c15ULL;
constexpr std::uint64_t kFnv1aOffsetBasis = 0xcbf29ce484222325ULL;
constexpr std::uint64_t kFnv1aPrime       = 0x100000001b3ULL;
constexpr std::uint64_t kPolyBase         = 1000003ULL;

std::size_t cell_index(Cell c, int width) noexcept {
  return static_cast<std::size_t>(c.y * width + c.x);
}

}  // namespace

HashAlgorithm parse_hash_algorithm(std::string s) {
  std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c) {
    return static_cast<char>(std::tolower(c));
  });
  if (s == "boost" || s == "boost_combine") return HashAlgorithm::BoostCombine;
  if (s == "fnv1a") return HashAlgorithm::Fnv1a;
  if (s == "poly" || s == "polynomial") return HashAlgorithm::PolyRolling;
  return HashAlgorithm::Zobrist;
}

Hasher::Hasher(
    const Map& map,
    std::size_t num_agents,
    std::uint64_t seed,
    const std::string& algo_name)
    : algo_(parse_hash_algorithm(algo_name)),
      width_(map.width),
      num_cells_(static_cast<std::size_t>(map.num_cells())),
      num_agents_(num_agents) {
  if (width_ <= 0 || num_cells_ == 0) {
    throw std::invalid_argument("Hasher requires a valid non-empty Map");
  }
  if (algo_ == HashAlgorithm::Zobrist) {
    auto tbl = std::make_shared<std::vector<std::uint64_t>>(num_agents_ * num_cells_);
    std::mt19937_64 rng(seed);
    for (auto& val : *tbl) {
      val = rng();
    }
    table_ = std::move(tbl);
  }
}

std::size_t Hasher::hash(const std::vector<Cell>& pos) const {
  switch (algo_) {
    case HashAlgorithm::Zobrist: {
      if (!table_ || pos.size() > num_agents_) {
        throw std::out_of_range("Zobrist table not initialized or pos.size() exceeds num_agents");
      }
      std::uint64_t h = 0;
      for (std::size_t i = 0; i < pos.size(); ++i) {
        h ^= (*table_)[i * num_cells_ + cell_index(pos[i], width_)];
      }
      return static_cast<std::size_t>(h);
    }
    case HashAlgorithm::BoostCombine: {
      std::uint64_t h = pos.size();
      for (const Cell& p : pos) {
        const std::uint64_t c = cell_index(p, width_);
        h ^= c + kBoostGoldenRatio + (h << 6) + (h >> 2);
      }
      return static_cast<std::size_t>(h);
    }
    case HashAlgorithm::Fnv1a: {
      std::uint64_t h = kFnv1aOffsetBasis;
      for (const Cell& p : pos) {
        h ^= static_cast<std::uint64_t>(cell_index(p, width_));
        h *= kFnv1aPrime;
      }
      return static_cast<std::size_t>(h);
    }
    case HashAlgorithm::PolyRolling: {
      std::uint64_t h = 0;
      for (const Cell& p : pos) {
        h = h * kPolyBase + (static_cast<std::uint64_t>(cell_index(p, width_)) + 1);
      }
      return static_cast<std::size_t>(h);
    }
  }
  return 0;
}
