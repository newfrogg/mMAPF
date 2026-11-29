#include "json_io.h"

#include <cctype>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <variant>
#include <vector>

namespace {

struct JsonValue;
using JsonArray = std::vector<JsonValue>;
using JsonObject = std::map<std::string, JsonValue>;

struct JsonValue {
  using Variant = std::variant<std::nullptr_t, bool, double, std::string, JsonArray, JsonObject>;
  Variant data;

  bool is_null() const { return std::holds_alternative<std::nullptr_t>(data); }
  bool is_bool() const { return std::holds_alternative<bool>(data); }
  bool is_number() const { return std::holds_alternative<double>(data); }
  bool is_string() const { return std::holds_alternative<std::string>(data); }
  bool is_array() const { return std::holds_alternative<JsonArray>(data); }
  bool is_object() const { return std::holds_alternative<JsonObject>(data); }

  double as_number() const {
    if (!is_number()) {
      throw std::runtime_error("Expected JSON number");
    }
    return std::get<double>(data);
  }

  int as_int(const std::string& field) const {
    const double v = as_number();
    if (!std::isfinite(v) || std::floor(v) != v) {
      throw std::runtime_error("Field '" + field + "' must be an integer");
    }
    return static_cast<int>(v);
  }

  std::int64_t as_int64(const std::string& field) const {
    const double v = as_number();
    if (!std::isfinite(v) || std::floor(v) != v) {
      throw std::runtime_error("Field '" + field + "' must be an integer");
    }
    return static_cast<std::int64_t>(v);
  }

  const std::string& as_string() const {
    if (!is_string()) {
      throw std::runtime_error("Expected JSON string");
    }
    return std::get<std::string>(data);
  }

  const JsonArray& as_array() const {
    if (!is_array()) {
      throw std::runtime_error("Expected JSON array");
    }
    return std::get<JsonArray>(data);
  }

  const JsonObject& as_object() const {
    if (!is_object()) {
      throw std::runtime_error("Expected JSON object");
    }
    return std::get<JsonObject>(data);
  }
};

class JsonParser {
public:
  explicit JsonParser(const std::string& src) : src_(src) {}

  JsonValue parse() {
    skip_ws();
    JsonValue v = parse_value();
    skip_ws();
    if (pos_ != src_.size()) {
      throw std::runtime_error("Trailing characters after JSON root");
    }
    return v;
  }

private:
  const std::string& src_;
  std::size_t pos_ = 0;

  void skip_ws() {
    while (pos_ < src_.size() && std::isspace(static_cast<unsigned char>(src_[pos_]))) {
      ++pos_;
    }
  }

  char peek() const {
    if (pos_ >= src_.size()) {
      throw std::runtime_error("Unexpected end of JSON input");
    }
    return src_[pos_];
  }

  char get() {
    const char c = peek();
    ++pos_;
    return c;
  }

  JsonValue parse_value() {
    skip_ws();
    const char c = peek();
    if (c == '{') return JsonValue{parse_object()};
    if (c == '[') return JsonValue{parse_array()};
    if (c == '"') return JsonValue{parse_string()};
    if (c == 't') {
      expect_literal("true");
      return JsonValue{true};
    }
    if (c == 'f') {
      expect_literal("false");
      return JsonValue{false};
    }
    if (c == 'n') {
      expect_literal("null");
      return JsonValue{nullptr};
    }
    if (c == '-' || std::isdigit(static_cast<unsigned char>(c))) {
      return JsonValue{parse_number()};
    }
    throw std::runtime_error(std::string("Unexpected JSON token starting with '") + c + "'");
  }

  void expect_literal(const char* lit) {
    for (const char* p = lit; *p != '\0'; ++p) {
      if (get() != *p) {
        throw std::runtime_error(std::string("Expected literal ") + lit);
      }
    }
  }

  std::string parse_string() {
    if (get() != '"') {
      throw std::runtime_error("Expected '\"'");
    }
    std::string out;
    while (true) {
      const char c = get();
      if (c == '"') {
        break;
      }
      if (c == '\\') {
        const char esc = get();
        switch (esc) {
          case '"': out.push_back('"'); break;
          case '\\': out.push_back('\\'); break;
          case '/': out.push_back('/'); break;
          case 'b': out.push_back('\b'); break;
          case 'f': out.push_back('\f'); break;
          case 'n': out.push_back('\n'); break;
          case 'r': out.push_back('\r'); break;
          case 't': out.push_back('\t'); break;
          case 'u': {
            if (pos_ + 4 > src_.size()) {
              throw std::runtime_error("Incomplete \\u escape in JSON string");
            }
            unsigned int code = 0;
            for (int i = 0; i < 4; ++i) {
              const char h = get();
              code <<= 4;
              if (h >= '0' && h <= '9') code |= static_cast<unsigned int>(h - '0');
              else if (h >= 'a' && h <= 'f') code |= static_cast<unsigned int>(h - 'a' + 10);
              else if (h >= 'A' && h <= 'F') code |= static_cast<unsigned int>(h - 'A' + 10);
              else throw std::runtime_error("Invalid hex in \\u escape");
            }
            if (code < 0x80) {
              out.push_back(static_cast<char>(code));
            } else if (code < 0x800) {
              out.push_back(static_cast<char>(0xC0 | (code >> 6)));
              out.push_back(static_cast<char>(0x80 | (code & 0x3F)));
            } else {
              out.push_back(static_cast<char>(0xE0 | (code >> 12)));
              out.push_back(static_cast<char>(0x80 | ((code >> 6) & 0x3F)));
              out.push_back(static_cast<char>(0x80 | (code & 0x3F)));
            }
            break;
          }
          default:
            throw std::runtime_error("Invalid escape in JSON string");
        }
      } else {
        out.push_back(c);
      }
    }
    return out;
  }

  double parse_number() {
    const std::size_t start = pos_;
    if (src_[pos_] == '-') {
      ++pos_;
    }
    if (pos_ >= src_.size() || !std::isdigit(static_cast<unsigned char>(src_[pos_]))) {
      throw std::runtime_error("Invalid JSON number");
    }
    while (pos_ < src_.size() && std::isdigit(static_cast<unsigned char>(src_[pos_]))) {
      ++pos_;
    }
    if (pos_ < src_.size() && src_[pos_] == '.') {
      ++pos_;
      if (pos_ >= src_.size() || !std::isdigit(static_cast<unsigned char>(src_[pos_]))) {
        throw std::runtime_error("Invalid JSON number fraction");
      }
      while (pos_ < src_.size() && std::isdigit(static_cast<unsigned char>(src_[pos_]))) {
        ++pos_;
      }
    }
    if (pos_ < src_.size() && (src_[pos_] == 'e' || src_[pos_] == 'E')) {
      ++pos_;
      if (pos_ < src_.size() && (src_[pos_] == '+' || src_[pos_] == '-')) {
        ++pos_;
      }
      if (pos_ >= src_.size() || !std::isdigit(static_cast<unsigned char>(src_[pos_]))) {
        throw std::runtime_error("Invalid JSON number exponent");
      }
      while (pos_ < src_.size() && std::isdigit(static_cast<unsigned char>(src_[pos_]))) {
        ++pos_;
      }
    }
    const std::string token = src_.substr(start, pos_ - start);
    try {
      std::size_t idx = 0;
      const double val = std::stod(token, &idx);
      if (idx != token.size() || !std::isfinite(val)) {
        throw std::runtime_error("Non-finite JSON number");
      }
      return val;
    } catch (const std::exception&) {
      throw std::runtime_error("Failed to parse JSON number: " + token);
    }
  }

  JsonArray parse_array() {
    if (get() != '[') {
      throw std::runtime_error("Expected '['");
    }
    JsonArray arr;
    skip_ws();
    if (peek() == ']') {
      get();
      return arr;
    }
    while (true) {
      arr.push_back(parse_value());
      skip_ws();
      const char c = get();
      if (c == ']') {
        break;
      }
      if (c != ',') {
        throw std::runtime_error("Expected ',' or ']' in JSON array");
      }
    }
    return arr;
  }

  JsonObject parse_object() {
    if (get() != '{') {
      throw std::runtime_error("Expected '{'");
    }
    JsonObject obj;
    skip_ws();
    if (peek() == '}') {
      get();
      return obj;
    }
    while (true) {
      skip_ws();
      std::string key = parse_string();
      skip_ws();
      if (get() != ':') {
        throw std::runtime_error("Expected ':' in JSON object");
      }
      obj[std::move(key)] = parse_value();
      skip_ws();
      const char c = get();
      if (c == '}') {
        break;
      }
      if (c != ',') {
        throw std::runtime_error("Expected ',' or '}' in JSON object");
      }
    }
    return obj;
  }
};

const JsonValue* require_key(const JsonObject& obj, const char* key) {
  auto it = obj.find(key);
  if (it == obj.end()) {
    throw std::runtime_error(std::string("Missing required JSON field: '") + key + "'");
  }
  return &it->second;
}

std::vector<Cell> parse_cell_list(const JsonValue& v, const std::string& field) {
  if (!v.is_array()) {
    throw std::runtime_error("Field '" + field + "' must be an array");
  }
  const JsonArray& arr = v.as_array();
  std::vector<Cell> out;
  out.reserve(arr.size());
  for (std::size_t i = 0; i < arr.size(); ++i) {
    if (!arr[i].is_array()) {
      throw std::runtime_error("Entry in '" + field + "' must be [x, y]");
    }
    const JsonArray& pair = arr[i].as_array();
    if (pair.size() != 2) {
      throw std::runtime_error("Coordinate in '" + field + "' must have length 2");
    }
    out.push_back(Cell{pair[0].as_int(field + ".x"), pair[1].as_int(field + ".y")});
  }
  return out;
}

}  // namespace

InstanceData parse_instance_json(const std::string& json_text) {
  JsonParser parser(json_text);
  const JsonValue root = parser.parse();
  const JsonObject& obj = root.as_object();

  InstanceData inst;
  if (auto it = obj.find("map"); it != obj.end() && !it->second.is_null()) {
    inst.map_path = it->second.as_string();
  }

  inst.width = require_key(obj, "width")->as_int("width");
  inst.height = require_key(obj, "height")->as_int("height");

  const JsonArray& grid_arr = require_key(obj, "grid")->as_array();
  inst.grid.reserve(grid_arr.size());
  for (const JsonValue& row_val : grid_arr) {
    inst.grid.push_back(row_val.as_string());
  }

  // Validate map grid dimensions and characters early
  const Map validated_map = make_map_from_grid(inst.width, inst.height, inst.grid);

  inst.starts = parse_cell_list(*require_key(obj, "starts"), "starts");
  inst.goals = parse_cell_list(*require_key(obj, "goals"), "goals");

  if (inst.starts.empty()) {
    throw std::runtime_error("Instance must have at least 1 agent");
  }
  if (inst.starts.size() != inst.goals.size()) {
    throw std::runtime_error("starts and goals must have identical lengths");
  }

  std::unordered_set<Cell, CellHash> seen_starts;
  seen_starts.reserve(inst.starts.size());
  for (std::size_t i = 0; i < inst.starts.size(); ++i) {
    if (!validated_map.is_free(inst.starts[i])) {
      throw std::runtime_error("Start cell for agent " + std::to_string(i) + " is blocked or out of bounds");
    }
    if (!seen_starts.insert(inst.starts[i]).second) {
      throw std::runtime_error("Duplicate start cell at agent " + std::to_string(i));
    }
    if (!validated_map.is_free(inst.goals[i])) {
      throw std::runtime_error("Goal cell for agent " + std::to_string(i) + " is blocked or out of bounds");
    }
  }

  // max_timestep is mandatory (Q8)
  inst.max_timestep = require_key(obj, "max_timestep")->as_int("max_timestep");
  if (inst.max_timestep < 0) {
    throw std::runtime_error("max_timestep must be >= 0");
  }

  if (auto it = obj.find("seed"); it != obj.end() && !it->second.is_null()) {
    inst.seed = it->second.as_int64("seed");
  }
  if (auto it = obj.find("time_limit_sec"); it != obj.end() && !it->second.is_null()) {
    inst.time_limit_sec = it->second.as_number();
    if (!std::isfinite(inst.time_limit_sec) || inst.time_limit_sec <= 0.0) {
      throw std::runtime_error("time_limit_sec must be > 0");
    }
  }

  return inst;
}

InstanceData load_instance_json_file(const std::string& path) {
  std::ifstream ifs(path);
  if (!ifs.is_open()) {
    throw std::runtime_error("Cannot open instance JSON file: " + path);
  }
  std::ostringstream oss;
  oss << ifs.rdbuf();
  return parse_instance_json(oss.str());
}

std::string serialize_solver_output(const SolverOutput& out) {
  std::ostringstream oss;
  oss << std::fixed << std::setprecision(4);
  oss << "{";
  oss << "\"solved\":" << (out.solved ? "true" : "false") << ",";
  oss << "\"runtime_ms\":" << out.runtime_ms << ",";
  oss << "\"init_ms\":" << out.init_ms << ",";
  oss << "\"total_ms\":" << out.total_ms << ",";
  oss << "\"sum_of_costs\":" << out.sum_of_costs << ",";
  oss << "\"makespan\":" << out.makespan << ",";
  oss << "\"lower_bound\":" << out.lower_bound << ",";
  oss << "\"search_iterations\":" << out.search_iterations << ",";
  oss << "\"hl_nodes\":" << out.hl_nodes << ",";
  oss << "\"ll_nodes\":" << out.ll_nodes << ",";
  oss << "\"swap_triggers\":" << out.swap_triggers << ",";
  oss << "\"swap_pulls\":" << out.swap_pulls << ",";
  oss << "\"backtracks\":" << out.backtracks << ",";
  oss << "\"profile_ms\":{"
      << "\"bfs\":" << out.profile_ms.bfs << ","
      << "\"pibt\":" << out.profile_ms.pibt << ","
      << "\"hash\":" << out.profile_ms.hash << ","
      << "\"rewire\":" << out.profile_ms.rewire
      << "},";
  oss << "\"trajectory\":[";
  for (std::size_t t = 0; t < out.trajectory.size(); ++t) {
    if (t > 0) oss << ",";
    oss << "[";
    const auto& cfg = out.trajectory[t];
    for (std::size_t i = 0; i < cfg.size(); ++i) {
      if (i > 0) oss << ",";
      oss << "[" << cfg[i].x << "," << cfg[i].y << "]";
    }
    oss << "]";
  }
  oss << "]";
  oss << "}";
  return oss.str();
}
