"""Module 3: DFA minimization (Table-Filling and Partition methods)."""
import itertools
import re

import pytest

from automata.minimize import hopcroft, merge, ordered_states, partition_method, table_filling
from automata.regex import PROJECT_RE, parse
from automata.subset import subset_construction
from automata.thompson import thompson
from test_subset import dfa_accepts
from test_thompson import python_regex

DFA, _, _ = subset_construction(thompson(parse(PROJECT_RE))[0])
GROUPS, MARKED = table_filling(DFA)
GROUPS_P, ROUNDS = partition_method(DFA)
GROUPS_H, HOPCROFT_STEPS = hopcroft(DFA)
SMALL, NAME = merge(DFA, GROUPS)

# The distinguishability table from the report (section 7.1): pair -> round in which it was marked.
REPORT = {
    "B": {"A": 1}, "C": {"A": 2, "B": 1}, "D": {"A": 1, "B": 1, "C": 1},
    "E": {"A": 0, "B": 0, "C": 0, "D": 0}, "F": {"A": 1, "B": 2, "C": 1, "D": 1, "E": 0},
    "G": {"A": 0, "B": 0, "C": 0, "D": 0, "E": None, "F": 0},
    "H": {"A": 2, "B": 1, "C": 2, "D": 1, "E": 0, "F": 1, "G": 0},
    "I": {"A": 0, "B": 0, "C": 0, "D": 0, "E": None, "F": 0, "G": None, "H": 0},
    "∅": {"A": 2, "B": 1, "C": 2, "D": 1, "E": 0, "F": 1, "G": 0, "H": 2, "I": 0},
}


def test_table_filling_matches_the_report_cell_by_cell():
    assert ordered_states(DFA) == ["A", "B", "C", "D", "E", "F", "G", "H", "I", "∅"]
    for p, row in REPORT.items():
        for q, rnd in row.items():
            assert MARKED.get((p, q), (None,))[0] == rnd, (p, q)
    assert len(MARKED) == 45 - 3  # all 45 pairs except (E,G), (E,I), (G,I)
    assert MARKED[("B", "A")] == (1, "on 'd' it goes to (E, ∅), marked in round 0")


def test_partition_rounds():
    assert [r["groups"] for r in ROUNDS] == [
        [["A", "B", "C", "D", "F", "H", "∅"], ["E", "G", "I"]],
        [["A", "C", "H", "∅"], ["B", "F"], ["D"], ["E", "G", "I"]],
        [["A"], ["C"], ["H"], ["∅"], ["B"], ["F"], ["D"], ["E", "G", "I"]],
    ]
    assert ROUNDS[0]["rows"][1] == {"State": "B", "Group": "G1", "a": "G1", "b": "G1", "c": "G1", "d": "G2"}


def test_all_three_methods_merge_E_G_I():
    assert sorted(map(sorted, GROUPS)) == sorted(map(sorted, GROUPS_P)) == sorted(map(sorted, GROUPS_H))
    assert [g for g in GROUPS if len(g) > 1] == [["E", "G", "I"]]
    assert GROUPS_H == [["A"], ["B"], ["C"], ["D"], ["E", "G", "I"], ["F"], ["H"], ["∅"]]  # display order


def test_hopcroft_steps():
    splits = [r for r in HOPCROFT_STEPS if r["Split"] != "no split"]
    assert HOPCROFT_STEPS[0]["Splitter"] == "{E, G, I}"  # the smaller initial group goes first
    assert splits[0]["Split"] == "{A, B, C, D, F, H, ∅} → {D} and {A, B, C, F, H, ∅}"
    assert len(splits) == 5 and HOPCROFT_STEPS[-1]["Worklist after"] == "empty"


def test_minimized_dfa_matches_the_report():
    assert SMALL.states == ["A", "B", "C", "D", "EGI", "F", "H", "∅"]
    assert SMALL.start == "A" and SMALL.finals == {"EGI"}
    rows = {r["State"]: [r[x] for x in "abcd"] for r in SMALL.table()}
    assert rows == {"→ A": ["B", "C", "D", "∅"], "B": ["∅", "∅", "∅", "EGI"], "C": ["∅", "F", "D", "∅"],
                    "D": ["∅", "∅", "EGI", "∅"], "* EGI": ["∅"] * 4, "F": ["∅", "H", "D", "EGI"],
                    "H": ["∅", "H", "D", "∅"], "∅": ["∅"] * 4}


def distinguishable(dfa, p, q, depth=8):
    """True if some string of length <= depth leads exactly one of p, q to a final state."""
    for n in range(depth + 1):
        for w in itertools.product(dfa.alphabet, repeat=n):
            a, b = p, q
            for x in w:
                (a,), (b,) = dfa.next(a, x), dfa.next(b, x)
            if (a in dfa.finals) != (b in dfa.finals):
                return True
    return False


@pytest.mark.parametrize("text", [PROJECT_RE, "(a + b)*abb", "a*", "(ab + ba)*", "a(b + c)*d", "(a + b)*a(a + b)",
                                  "(aa + bb + (ab + ba)(aa + bb)*(ab + ba))*", "(a + b)*"])
def test_minimized_dfa_is_correct_and_minimal(text):
    tree = parse(text)
    dfa, _, _ = subset_construction(thompson(tree)[0])
    groups, _ = table_filling(dfa)
    groups_p, _ = partition_method(dfa)
    groups_h, _ = hopcroft(dfa)
    assert sorted(map(sorted, groups)) == sorted(map(sorted, groups_p)) == sorted(map(sorted, groups_h))  # all agree
    small, _ = merge(dfa, groups)
    oracle = re.compile(python_regex(tree))
    for n in range(8):                                                       # same language
        for word in map("".join, itertools.product(dfa.alphabet, repeat=n)):
            assert dfa_accepts(small, word) == bool(oracle.fullmatch(word)), (text, word)
    for i, p in enumerate(small.states):                                     # no two states can merge
        for q in small.states[:i]:
            assert distinguishable(small, p, q), (text, p, q)
