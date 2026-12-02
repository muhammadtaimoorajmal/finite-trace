"""Module 1: Thompson's construction."""
import itertools
import re

import pytest

from automata.model import EPS
from automata.regex import PROJECT_RE, parse
from automata.thompson import thompson

EXAMPLE_RE = "(a + b)*abb"  # the instructions' example: checks the engine is correct in general


def python_regex(node):
    """Translate our syntax tree into Python's regex syntax (an independent check)."""
    kind = node[0]
    if kind == "symbol":
        return node[1]
    if kind == "eps":
        return ""
    if kind == "star":
        return f"(?:{python_regex(node[1])})*"
    if kind == "concat":
        return f"(?:{python_regex(node[1])})(?:{python_regex(node[2])})"
    return f"(?:{python_regex(node[1])}|{python_regex(node[2])})"


def nfa_accepts(nfa, word):
    """Simulate an ε-NFA directly (written separately here so the test does not trust the app)."""
    def closure(states):
        todo, seen = list(states), set(states)
        while todo:
            for q in nfa.next(todo.pop(), EPS):
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
        return seen
    current = closure({nfa.start})
    for x in word:
        current = closure({q for p in current for q in nfa.next(p, x)})
    return bool(current & nfa.finals)


def test_project_nfa_matches_the_report():
    nfa, steps = thompson(parse(PROJECT_RE))
    assert len(nfa.states) == 36 and nfa.start == "q0" and nfa.finals == {"q35"}
    assert nfa.alphabet == ["a", "b", "c", "d"]
    assert sum(len(t) for (_, x), t in nfa.delta.items() if x != EPS) == 13
    assert sum(len(t) for (_, x), t in nfa.delta.items() if x == EPS) == 28
    assert nfa.next("q0", EPS) == {"q1", "q29"}
    assert nfa.next("q2", EPS) == {"q3", "q19"}     # star: enter the loop or skip it
    assert nfa.next("q18", EPS) == {"q3", "q19"}    # star: repeat or leave
    assert nfa.next("q24", "a") == {"q25"} and nfa.next("q33", "d") == {"q34"}
    assert len(steps) == 26 and steps[-1]["Rule"] == "Union" and steps[-1]["Start"] == "q0"
    assert steps[6] == {"Step": 7, "Rule": "Union", "Sub-expression": "b + bbb", "Start": "q4", "Final": "q13",
                        "Transitions added": "q4 --ε--> q5,  q4 --ε--> q7,  q6 --ε--> q13,  q12 --ε--> q13"}


def test_example_nfa_has_14_states():
    nfa, _ = thompson(parse(EXAMPLE_RE))
    assert len(nfa.states) == 14 and nfa.start == "q0" and nfa.finals == {"q13"}


def test_every_rule_adds_at_most_two_states():
    nfa, steps = thompson(parse(PROJECT_RE))
    symbols = sum(1 for s in steps if s["Rule"] == "Symbol")
    joins = sum(1 for s in steps if s["Rule"] in ("Union", "Kleene star"))
    assert len(nfa.states) == 2 * symbols + 2 * joins  # concatenation adds no states


@pytest.mark.parametrize("text", [PROJECT_RE, EXAMPLE_RE, "a*", "ε", "a + ε", "(ab + ba)*", "a(b + c)*d",
                                  "(a + b)*a(a + b)", "(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*", "a**b"])
def test_nfa_accepts_exactly_the_language(text):
    tree = parse(text)
    nfa, _ = thompson(tree)
    oracle = re.compile(python_regex(tree))
    for n in range(7):
        for word in map("".join, itertools.product(nfa.alphabet or ["a"], repeat=n)):
            assert nfa_accepts(nfa, word) == bool(oracle.fullmatch(word)), (text, word)
