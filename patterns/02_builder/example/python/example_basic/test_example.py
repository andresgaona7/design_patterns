from example import run_example


def test_example_behavior():
    assert run_example().title == "Sprint"
    assert run_example().sections == ["Done"]
