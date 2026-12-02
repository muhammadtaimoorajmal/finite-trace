"""The Streamlit interface (run headless with Streamlit's AppTest)."""
from streamlit.testing.v1 import AppTest


def app(text=None):
    at = AppTest.from_file("../app.py", default_timeout=30).run()
    if text is not None:
        at.text_input(key="regex").set_value(text).run()
    return at


def test_project_expression_builds_the_thompson_nfa():
    at = app()
    assert not at.exception
    assert "Valid regular expression" in at.success[0].value
    assert [m.value for m in at.metric][1:] == ["36", "41", "28"]
    assert any("26 fragments" in m.value for m in at.markdown)


def test_example_button_loads_the_instructions_example():
    at = app()
    next(b for b in at.button if b.label == "Example (a + b)*abb").click().run()
    assert at.text_input(key="regex").value == "(a + b)*abb"
    assert at.metric[1].value == "14" and not at.exception


def test_invalid_expressions_show_errors_and_nothing_else():
    for text, message in [("(a+b", "Missing closing parenthesis at position 4"),
                          ("a++b", "Invalid repetition '++' at position 3"),
                          (r"a\b", r"Invalid symbol '\\'")]:
        at = app(text)
        assert message in at.error[0].value and "Invalid Regular Expression" in at.error[0].value
        assert not at.tabs and not at.exception
