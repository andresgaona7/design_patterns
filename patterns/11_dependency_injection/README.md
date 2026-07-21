# Dependency Injection

Receive dependencies from the outside so code is easier to test and change.

## Chapter Structure

```text
11_dependency_injection/
├── README.md
├── example/
│   ├── python/
│   └── cpp/
└── exercise/
    └── README.md
```

The theory and review material live in this file. The worked implementations are
grouped by learning stage, and both languages follow one shared exercise brief.

## Design Problem

Start from a design that works but is becoming hard to change. Look for conditionals,
duplicated logic, tight coupling, or responsibilities that change for different
reasons. The goal is to identify the pressure that Dependency Injection addresses before
introducing the pattern.

Ask:

- What part of the design changes most often?
- Which code currently knows too many implementation details?
- What should remain stable when a new variation is added?
- Would a simpler function, data structure, or direct call solve the problem?

## Intent

Receive dependencies from the outside so code is easier to test and change.

## When It Helps

Use the pattern when the direct design makes client code know too much about
concrete classes, branching rules, subsystem details, or state transitions, and
when that coupling represents a real source of change.

## When to Be Careful

Do not add the pattern only to give the design a pattern name. If a function, data
structure, or direct call is easier to understand and change, prefer that simpler
design.

## Worked Example

The same scenario is implemented in Python and C++:

```text
example/
├── python/
│   ├── example.py
│   └── test_example.py
└── cpp/
    ├── example.cpp
    ├── example.hpp
    ├── main.cpp
    ├── test_example.cpp
    └── CMakeLists.txt
```

Run the Python example:

```bash
cd example/python
python -m pytest
```

Build and test the C++17 example:

```bash
cd example/cpp
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

Read the tests after the implementation. They show the public behavior that matters
without requiring a particular private class structure.

## Python and C++

Python often expresses roles with functions, protocols, or duck typing and therefore
needs less ceremony. C++ makes interface boundaries, ownership, and lifetimes more
explicit. Use those differences to understand both the benefit and the cost of the
pattern rather than forcing the two implementations to look identical.

## Exercise

Implement the pattern in both languages using the shared [exercise](exercise/README.md).
The exercise intentionally has no reference solution because the previous solution
files duplicated the worked example.

## Common Mistakes

- Adding extra classes before the design pressure is real.
- Naming code after the pattern while missing its intent.
- Moving complexity without making the client more stable or understandable.
- Making tests depend on internal class structure.
- Translating one language line by line instead of using its natural design tools.

## Review Checklist

- Can you state the problem the pattern solved?
- Is the client code simpler or more stable after the change?
- Did the pattern reduce a real source of change pressure?
- Can a new variation be added without changing stable client behavior?
- Are tests written against behavior rather than concrete class names?
- Is there a simpler design that would be easier to maintain?
