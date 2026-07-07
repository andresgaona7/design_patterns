from example import run_example


def test_example_behavior():
    assert run_example() == "email:deploy|sms:deploy"
