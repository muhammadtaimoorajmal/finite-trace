"""Module 4: the string simulation module."""
import itertools
import re

from automata.minimize import merge, table_filling
from automata.regex import PROJECT_RE, parse
from automata.simulate import accepts, check_word, run, trace
from automata.subset import subset_construction
from automata.thompson import thompson

DFA, _, _ = subset_construction(thompson(parse(PROJECT_RE))[0])
SMALL, _ = merge(DFA, table_filling(DFA)[0])
LANG = re.compile(r"b*cc|ad|bbd")


def test_traces_match_the_report():
    assert trace(SMALL, "bbd") == ["A --b--> C", "C --b--> F", "F --d--> EGI", "EGI is Final State → String Accepted"]
    assert trace(SMALL, "bbbbcc") == ["A --b--> C", "C --b--> F", "F --b--> H", "H --b--> H", "H --c--> D",
                                      "D --c--> EGI", "EGI is Final State → String Accepted"]
    assert trace(SMALL, "bd") == ["A --b--> C", "C --d--> ∅", "∅ is not a Final State → String Rejected"]
    assert trace(SMALL, "") == ["A is not a Final State → String Rejected"]
    assert run(SMALL, "ad") == ["A", "B", "EGI"]


def test_both_dfas_accept_exactly_the_project_language():
    for n in range(8):
        for word in map("".join, itertools.product("abcd", repeat=n)):
            expected = bool(LANG.fullmatch(word))
            assert accepts(SMALL, word) == accepts(DFA, word) == expected, word


def test_symbols_outside_the_alphabet_are_reported():
    assert "'x'" in check_word(SMALL, "abx") and "String Rejected" in check_word(SMALL, "abx")
    assert check_word(SMALL, "bbd") is None and check_word(SMALL, "") is None
