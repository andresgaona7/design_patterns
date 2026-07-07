# C++ Setup

Examples are written for C++17 and use CMake plus simple `assert` tests.

Typical commands inside a C++ example or solution folder:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```
