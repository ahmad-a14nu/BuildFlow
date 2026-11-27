# Demo project: static library "core" + executable "app",
# debug/release profiles, a test task and a release guard.
# The CI workflow is NOT expressible here; it lives in a separate script (see ci.sh).
cmake_minimum_required(VERSION 3.20)
project(demo VERSION 1.0 LANGUAGES CXX)

# Profiles = CMake build types (chosen with -DCMAKE_BUILD_TYPE=Debug|Release)
set(CMAKE_CXX_FLAGS_DEBUG   "-O0 -g -Wall -DDEBUG")
set(CMAKE_CXX_FLAGS_RELEASE "-O2 -Wall -Werror -DNDEBUG")

add_library(core STATIC src/core.cpp src/util.cpp)
target_include_directories(core PUBLIC include)

add_executable(app src/main.cpp)
target_link_libraries(app PRIVATE core)

# Task: run the tests (a "custom target" that never produces a file)
add_custom_target(tests COMMAND app --test)
add_dependencies(tests app)

# Release guard: "release" can only run after "tests" succeeded
add_custom_target(release COMMAND ${CMAKE_COMMAND} -E echo "release allowed: tests passed")
add_dependencies(release tests)
