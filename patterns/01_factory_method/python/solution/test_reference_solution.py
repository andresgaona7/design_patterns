from reference_solution import run_example


def test_reference_solution_behavior():
    assert run_example() == ["email:build complete", "sms:build complete"]
