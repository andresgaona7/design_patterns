# Dependency Injection Notes

## Intent
Receive dependencies from the outside so code is easier to test and change.

## When It Helps
Use this pattern when the direct solution would make client code know too much about concrete classes, branching rules, subsystem details, or state transitions.

## When To Be Careful
Avoid adding the pattern just to name it. If a simple function, data structure, or direct call is easier to understand and change, prefer the simpler design.
