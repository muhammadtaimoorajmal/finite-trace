"""Module 2: ε-closure and subset construction."""
import itertools
import re

import pytest

from automata.model import EPS
from automata.regex import PROJECT_RE, parse
from automata.subset import epsilon_closure, move, subset_construction
from automata.thompson import thompson
from test_thompson import python_regex

NFA, _ = thompson(parse(PROJECT_RE))
DFA, SUBSETS, STEPS = subset_construction(NFA)


def dfa_accepts(dfa, word):
    state = dfa.start
    for x in word:
        (state,) = dfa.next(state, x)  # exactly one next state
    return state in dfa.finals


def test_epsilon_closure_and_move():
    assert epsilon_closure(NFA, {"q0"}) == {"q0", "q1", "q2", "q3", "q4", "q5", "q7", "q14", "q19", "q20", "q24", "q29"}
    assert epsilon_closure(NFA, {"q5"}) == {"q5"}                      # no ε-moves: only itself
    assert epsilon_closure(NFA, {"q34"}) == {"q34", "q35"}
    assert move(NFA, epsilon_closure(NFA, {"q0"}), "b") == {"q6", "q8", "q15", "q30"}
    assert move(NFA, {"q5"}, "a") == set()


def test_project_dfa_matches_the_report():
    assert DFA.states == ["A", "B", "C", "D", "∅", "E", "F", "G", "H", "I"]
    assert DFA.start == "A" and DFA.finals == {"E", "G", "I"}
    assert SUBSETS["B"] == "{q25, q26}" and SUBSETS["D"] == "{q21, q22}"
    assert SUBSETS["E"] == "{q27, q28, q35}" and SUBSETS["I"] == "{q34, q35}" and SUBSETS["∅"] == "∅"
    rows = {r["State"]: [r[x] for x in "abcd"] for r in DFA.table()}
    assert rows == {"→ A": ["B", "C", "D", "∅"], "B": ["∅", "∅", "∅", "E"], "C": ["∅", "F", "D", "∅"],
                    "D": ["∅", "∅", "G", "∅"], "∅": ["∅"] * 4, "* E": ["∅"] * 4, "F": ["∅", "H", "D", "I"],
                    "* G": ["∅"] * 4, "H": ["∅", "H", "D", "∅"], "* I": ["∅"] * 4}


def test_steps_list_every_computation():
    assert len(STEPS) == len(DFA.states) * len(DFA.alphabet)
    assert sum(1 for s in STEPS if s["move(T, x)"] != "∅") == 12   # the 12 useful moves in the report
    assert STEPS[1] == {"DFA state": "A", "Symbol": "b", "move(T, x)": "{q6, q8, q15, q30}",
                        "ε-closure(move)": SUBSETS["C"], "Result": "C  (new)"}


def test_every_dfa_state_is_a_subset_and_finals_contain_the_nfa_final():
    for name, subset in SUBSETS.items():
        members = set() if subset == "∅" else set(subset.strip("{}").split(", "))
        assert members <= set(NFA.states)
        assert (name in DFA.finals) == bool(members & NFA.finals)


def test_dfa_is_complete_and_has_no_epsilon_moves():
    assert all(len(DFA.next(s, x)) == 1 for s in DFA.states for x in DFA.alphabet)
    assert EPS not in DFA.symbols()


@pytest.mark.parametrize("text", [PROJECT_RE, "(a + b)*abb", "a*", "(ab + ba)*", "a(b + c)*d", "(a + b)*a(a + b)",
                                  "(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*"])
def test_dfa_accepts_exactly_the_language(text):
    tree = parse(text)
    dfa, _, _ = subset_construction(thompson(tree)[0])
    oracle = re.compile(python_regex(tree))
    for n in range(8):
        for word in map("".join, itertools.product(dfa.alphabet, repeat=n)):
            assert dfa_accepts(dfa, word) == bool(oracle.fullmatch(word)), (text, word)
