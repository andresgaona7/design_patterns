from reference_solution import run_example


def test_reference_solution_behavior():
    assert run_example() == "email:deploy|sms:deploy"
