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
    assert "Project 29 regular expression accepted" in at.success[0].value
    assert [m.value for m in at.metric][1:] == ["36", "41", "28"]
    assert any("26 fragments" in m.value for m in at.markdown)


def test_other_expressions_are_declined_and_reset_restores_project_29():
    at = app("(a + b)*abb")
    assert "built only for Project 29" in at.warning[0].value and not at.tabs
    next(b for b in at.button if b.label == "Reset to Project 29").click().run()
    assert at.metric[1].value == "36" and not at.exception


def test_invalid_expressions_show_errors_and_nothing_else():
    for text, message in [("(a+b", "Missing closing parenthesis at position 4"),
                          ("a++b", "Invalid repetition '++' at position 3"),
                          (r"a\b", r"Invalid symbol '\\'")]:
        at = app(text)
        assert message in at.error[0].value and "Invalid Regular Expression" in at.error[0].value
        assert not at.tabs and not at.exception
