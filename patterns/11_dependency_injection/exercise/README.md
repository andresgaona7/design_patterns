# Dependency Injection Exercise

Implement the same design idea in Python and C++17.

## Shared Goal

Receive dependencies from the outside so code is easier to test and change.

Choose one small, realistic scenario and use that same scenario in both languages.
Before coding, write down:

1. The design pressure in the direct or naive version.
2. The roles that belong to the pattern.
3. The public behavior the client should depend on.
4. One likely future change the pattern should make easier.

Do not create two unrelated demonstrations. Python and C++ should expose equivalent
behavior even when their implementation details differ.

## Files to Create

```text
exercise/
├── README.md
├── python/
│   ├── your_solution.py
│   └── test_your_solution.py
└── cpp/
    ├── CMakeLists.txt
    ├── your_solution.hpp
    ├── your_solution.cpp
    └── test_your_solution.cpp
```

Create the language directories and implementation files when you begin. No reference
solution is provided.

## Shared Behavioral Test

Define at least one input and exact expected result that both implementations share.
Then test:

- the main public behavior;
- at least two pattern-specific variations;
- the likely future change you identified; and
- one important edge case or invalid input.

Tests should call the public API. Avoid assertions about private fields, exact concrete
class names, or the number of internal method calls unless that interaction is the
behavior being designed.

## Python Requirements

- Add type annotations to public operations.
- Use protocols, abstract base classes, callables, or duck typing deliberately.
- Prefer the smallest design that makes the pattern and extension point visible.
- Run the tests from `exercise/python` with `python -m pytest`.

## C++17 Requirements

- Define the public contract in the header first.
- Make ownership and lifetimes explicit.
- Give polymorphic base classes virtual destructors.
- Prefer RAII and smart pointers when dynamic ownership is required.
- Mark operations `const` where appropriate.
- Build and test from `exercise/cpp`:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

## Definition of Done

- Python and C++ implement the same scenario and observable behavior.
- The design clearly demonstrates Dependency Injection, not merely similarly named classes.
- The likely future change does not require rewriting stable client code.
- Tests verify behavior through the public API.
- Each implementation uses language-appropriate ownership and abstraction tools.
- You can explain why the pattern is preferable to the direct solution here.

## Reflection

After both versions pass, compare them:

1. Which roles require explicit interfaces in C++?
2. Which Python language feature removes ceremony?
3. Where is ownership visible in C++ and implicit in Python?
4. Which version would be easier to simplify if the change pressure disappeared?
