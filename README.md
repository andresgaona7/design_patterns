# Design Patterns Course

This repository is a hands-on course for learning practical design patterns in Python and C++.

The course is intentionally example-driven. For each pattern, you will read the
problem, study a worked implementation, and complete your own exercise. Some chapters
also provide a reference solution for comparison.

## How to Study

Most chapters use separate notes, problem, example, exercise, solution, and review
folders. Follow the study flow in each pattern's main `README.md`; it is the source of
truth for that chapter.

Factory Method pilots a simpler stage-first layout. Its main `README.md` contains the
theory and review material, while Python and C++ live next to each other under
`example/` and `exercise/`.

## Important Rule

The `exercise/` folders are yours. They contain instructions only. Completed student solution files are deliberately not included.

## Course Order

See `course_plan.md` for the 8-week schedule.

## Shared References

The `shared/` folder contains course-wide material that applies across many
patterns:

- `shared/glossary.md`: common design-pattern vocabulary.
- `shared/python_setup.md`: Python environment and test commands.
- `shared/cpp_setup.md`: C++17, CMake, build, and test commands.
- `shared/pattern_comparison_table.md`: how Python and C++ differ when
  implementing the same patterns.

Use these files before starting the first pattern and return to them whenever a
lesson mentions interfaces, ownership, testing, or language-specific tradeoffs.

## Capstone

The `capstone/` folder is the final project for the course. It asks you to build
one small application twice: once in Python and once in C++.

The capstone should use at least five patterns from the course and include tests
for both language versions. After implementing it, fill in
`capstone/design_notes.md` with:

- the patterns you used,
- the problem each pattern solved,
- at least one pattern you intentionally avoided,
- the main differences between your Python and C++ designs.

Do the capstone after completing the individual pattern exercises. It is meant
to combine the course concepts, not introduce them for the first time.

## Progress Tracking

Course progress is tracked in `.workspace/course_progress.md`. The saved plan is
available in `.workspace/design_patterns_course_plan.md`.
