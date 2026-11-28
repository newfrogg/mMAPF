cmake_minimum_required(VERSION 3.16)
project(tv2_lacam LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

add_compile_options(-O2 -Wall -Wextra)

# Reuse tv1_core directly from src/tv1 (map_loader, dist_table, swap_trick, pibt)
set(TV1_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../tv1")

if(NOT TARGET tv1_core)
  add_library(tv1_core STATIC
    ${TV1_DIR}/map_loader.cpp
    ${TV1_DIR}/dist_table.cpp
    ${TV1_DIR}/swap_trick.cpp
    ${TV1_DIR}/pibt.cpp
  )
  target_include_directories(tv1_core PUBLIC ${TV1_DIR})
endif()

add_library(tv2_core STATIC
  hasher.cpp
  lnode.cpp
  hnode.cpp
  lacam.cpp
  validator.cpp
  profiler.cpp
)
target_include_directories(tv2_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_link_libraries(tv2_core PUBLIC tv1_core)

add_executable(lacam
  main.cpp
  json_io.cpp
)
target_link_libraries(lacam PRIVATE tv2_core)

enable_testing()

add_executable(tv2_tests
  tests/test_tv2.cpp
  json_io.cpp
)
target_link_libraries(tv2_tests PRIVATE tv2_core)
target_compile_definitions(tv2_tests PRIVATE
  TV2_SOURCE_DIR="${CMAKE_CURRENT_SOURCE_DIR}"
  TV1_SOURCE_DIR="${TV1_DIR}"
  TV2_REPO_ROOT="${CMAKE_CURRENT_SOURCE_DIR}/../.."
)

add_test(NAME tv2_unit_tests COMMAND tv2_tests)
