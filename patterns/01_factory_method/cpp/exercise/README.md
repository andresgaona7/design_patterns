# C++ Exercise: Factory Method

Implement your own C++17 version of Factory Method.

## Task

Create a small example that demonstrates this intent: Choose a concrete product by asking a creator object instead of hard-coding constructors.

## Suggested Files

You may create these files yourself in this directory:

```text
CMakeLists.txt
main.cpp
your_solution.hpp
your_solution.cpp
test_your_solution.cpp
```

These files are intentionally not provided by the course scaffold.

## Expected Behavior

- The design should expose a stable public API for the client.
- Ownership and lifetimes should be explicit.
- Tests should verify behavior using assertions or a test framework of your choice.

## Hints

- Start with the header and define the public contract first.
- Prefer RAII and value semantics unless dynamic polymorphism is the point of the exercise.
- Keep the example small enough that the pattern remains visible.
