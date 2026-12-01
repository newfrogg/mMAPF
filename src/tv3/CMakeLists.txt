cmake_minimum_required(VERSION 3.16)
project(tv3_lifelong LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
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

add_library(tv3_core task_generator.cpp assignment.cpp pibt_step.cpp lifelong_loop.cpp)
target_compile_options(tv3_core PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(tv3_core PUBLIC tv1_core)
add_executable(lifelong main.cpp)
target_include_directories(lifelong PRIVATE third_party)
target_link_libraries(lifelong PRIVATE tv3_core)
enable_testing()
add_executable(tv3_tests tests.cpp)
target_link_libraries(tv3_tests PRIVATE tv3_core)
add_test(NAME tv3_unit COMMAND tv3_tests)
