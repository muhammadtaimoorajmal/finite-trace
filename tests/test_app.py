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
    assert [m.value for m in at.metric] == ["{a, b, c, d}", "36", "10", "8"]
    assert len(at.tabs) == 5  # three main tabs + the two minimization methods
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


def test_subset_construction_tab():
    at = app()
    assert any("A = ε-closure({q0}) = {q0, q1, q2, q3, q4, q5, q7, q14, q19, q20, q24, q29}" in i.value for i in at.info)
    assert any("Final states: E, G, I" in s.value for s in at.success)
    at.toggle[0].set_value(True).run()
    assert not at.exception


def test_minimization_tab():
    at = app()
    assert any("Both methods give the same groups: True" in s.value and "E, G, I → EGI" in s.value
               and "from 10 to 8 states" in s.value for s in at.success)
    assert any("Unmarked (equivalent) pairs: (E, G), (E, I), (G, I)" in i.value for i in at.info)
    assert any(m.value.startswith("**P2:**") for m in at.markdown)
