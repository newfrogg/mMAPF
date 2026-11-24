cmake_minimum_required(VERSION 3.16)
project(tv1_pibt LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

add_compile_options(-O2 -Wall -Wextra)

add_library(tv1_core STATIC
  map_loader.cpp
  dist_table.cpp
  swap_trick.cpp
  pibt.cpp
)
target_include_directories(tv1_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})

add_executable(pibt
  main.cpp
  json_io.cpp
)
target_link_libraries(pibt PRIVATE tv1_core)

enable_testing()

add_executable(tv1_tests
  tests/test_tv1.cpp
  json_io.cpp
)
target_link_libraries(tv1_tests PRIVATE tv1_core)
target_compile_definitions(tv1_tests PRIVATE
  TV1_SOURCE_DIR="${CMAKE_CURRENT_SOURCE_DIR}"
  TV1_REPO_ROOT="${CMAKE_CURRENT_SOURCE_DIR}/../.."
)

add_test(NAME tv1_unit_tests COMMAND tv1_tests)

# Smoke-test compilation confirming tv2/tv3 can include public headers cleanly without json_io
add_executable(tv_header_smoke
  tests/test_header_smoke.cpp
)
target_link_libraries(tv_header_smoke PRIVATE tv1_core)
add_test(NAME tv1_header_smoke COMMAND tv_header_smoke)
