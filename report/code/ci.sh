#!/bin/sh
# CI workflow for the CMake version (CMakeLists.txt cannot express it).
set -e
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target app
cmake --build build --target tests
