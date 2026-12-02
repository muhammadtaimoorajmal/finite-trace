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
    assert len(at.tabs) == 9  # six main tabs + the three minimization methods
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
    assert any("All three methods give the same groups: True" in s.value and "E, G, I → EGI" in s.value
               and "from 10 to 8 states" in s.value for s in at.success)
    assert any("Unmarked (equivalent) pairs: (E, G), (E, I), (G, I)" in i.value for i in at.info)
    assert any(m.value.startswith("**P2:**") for m in at.markdown)
    assert any("worklist is empty" in i.value and "{E, G, I}" in i.value for i in at.info)


def run_string(at, word):
    at.text_input[1].set_value(word)
    next(b for b in at.button if b.label == "Run ▶").click().run()
    return at


def test_string_simulation_steps_and_result():
    at = run_string(app(), "bbd")
    assert any("Minimized DFA reading “bbd”" in m.value for m in at.markdown)
    for _ in range(3):
        next(b for b in at.button if b.key == "Minimized DFA:bbdn").click().run()
    assert any("Step 3 of 3" in c.value for c in at.caption)
    assert any(s.value == "EGI is Final State → String Accepted" for s in at.success)
    steps = ["A --b--> C", "C --b--> F", "F --d--> EGI", "EGI is Final State → String Accepted"]
    assert any(c.value == "\n".join(steps) for c in at.code)


def test_string_simulation_on_the_dfa_before_minimization_and_bad_input():
    at = app()
    at.radio[0].set_value("DFA (before minimization)").run()
    at = run_string(at, "bbbd")
    for _ in range(4):
        next(b for b in at.button if b.key == "DFA (before minimization):bbbdn").click().run()
    assert any(e.value == "∅ is not a Final State → String Rejected" for e in at.error)
    at = run_string(at, "abx")
    assert any("'x'" in e.value for e in at.error) and not at.exception
    at = run_string(at, "Λ")  # Λ means the empty string, as in the RE
    assert any(c.value == "A is not a Final State → String Rejected" for c in at.code)


def test_multiple_strings_table():
    at = app()
    at.text_area[0].set_value("\n".join(["cc", "bd", "ε", "abx", "Λ"])).run()
    assert any("'x'" in e.value for e in at.error)
    data = next(d.value for d in at.dataframe if "DFA agrees" in d.value.columns)
    assert list(data["String"]) == ["cc", "bd", "ε", "ε"]
    assert list(data["Result"]) == ["✅ Accepted", "❌ Rejected", "❌ Rejected", "❌ Rejected"]
    assert list(data["DFA agrees"]) == ["yes", "yes", "yes", "yes"]


def test_input_and_output_example_follows_the_instructions():
    at = app()
    assert any(c.value == "Regular Expression: (b + bbb + bb)* cc + ad + bbd\nTest String: bbd" for c in at.code)
    assert any(s.value == "String Result: Accepted" for s in at.success)
    at = run_string(at, "bd")
    assert any(c.value.endswith("Test String: bd") for c in at.code)
    assert any(e.value == "String Result: Rejected" for e in at.error)


def test_theory_and_code_tab_lists_every_concept():
    at = app()
    concepts = next(m.value for m in at.markdown if m.value.startswith("| Automata concept"))
    for concept in ["Thompson's Construction", "ε-closure", "subsets of NFA states", "Table-Filling", "Partition",
                    "Hopcroft", "Merging", "String acceptance", "State diagrams"]:
        assert concept in concepts
    background = next(m.value for m in at.markdown if "5-tuple" in m.value)
    for term in ["Regular expression (RE)", "ε-NFA", "DFA", "ε-closure(T)", "Equivalent states", "State explosion",
                 "up to 2^36 subsets", "10 DFA states", "10 → 8 states"]:
        assert term in background
