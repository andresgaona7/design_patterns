cmake_minimum_required(VERSION 3.16)
project(design_pattern_reference_solution LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

enable_testing()
add_executable(pattern_reference_solution main.cpp reference_solution.cpp)
add_executable(pattern_test test_reference_solution.cpp reference_solution.cpp)
add_test(NAME pattern_test COMMAND pattern_test)
