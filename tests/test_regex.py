"""Module 1: regular-expression validation and parsing."""
import re

import pytest

from automata.regex import EXAMPLE_RE, PROJECT_RE, RegexError, parse, to_text, validate


@pytest.mark.parametrize("text", [PROJECT_RE, EXAMPLE_RE, "(b+bbb+bb)*cc+ad+bbd", " a ", "ε", "a**", "(a)", "Λ + a"])
def test_valid_expressions_are_accepted(text):
    validate(text)


@pytest.mark.parametrize("text, message", [
    ("", "Please enter a regular expression"),
    ("   ", "Please enter a regular expression"),
    ("(a+b", "Missing closing parenthesis at position 4"),   # the example from the instructions
    ("(a+b", "the '(' at position 1 is never closed"),
    ("a++b", "Invalid repetition '++' at position 3"),        # the example from the instructions
    ("a+b)", "Unmatched closing parenthesis at position 4"),
    ("*ab", "Invalid repetition: '*' at position 1 has nothing to repeat"),
    ("a+*b", "'*' at position 3 has nothing to repeat"),
    ("a+", "'+' at position 2 has no right operand"),
    ("+a", "'+' at position 1 has no left operand"),
    ("(+a)", "'+' at position 2 has no left operand"),
    ("(a+)b", "'+' at position 3 has no right operand"),
    ("a()b", "Empty parentheses '()' at position 2"),
    ("a#b", "Invalid symbol '#' at position 2"),
    ("a|b", "Invalid symbol '|' at position 2"),
])
def test_invalid_expressions_give_clear_messages(text, message):
    with pytest.raises(RegexError, match=re.escape(message)):  # compare the text literally
        validate(text)


@pytest.mark.parametrize("text, tree", [
    ("a", ("symbol", "a")),
    ("ε", ("eps",)),
    ("ab", ("concat", ("symbol", "a"), ("symbol", "b"))),
    ("a + b", ("union", ("symbol", "a"), ("symbol", "b"))),
    ("a*", ("star", ("symbol", "a"))),
    # precedence: star, then concatenation, then union
    ("ab* + c", ("union", ("concat", ("symbol", "a"), ("star", ("symbol", "b"))), ("symbol", "c"))),
    # union and concatenation group from the left
    ("a + b + c", ("union", ("union", ("symbol", "a"), ("symbol", "b")), ("symbol", "c"))),
    ("(a + b)*", ("star", ("union", ("symbol", "a"), ("symbol", "b")))),
])
def test_parser_follows_precedence(text, tree):
    assert parse(text) == tree


def test_project_expression_structure():
    tree = parse(PROJECT_RE)
    assert tree[0] == "union"                       # ... + bbd
    assert to_text(tree) == "(b + bbb + bb)*cc + ad + bbd"
    assert to_text(tree[2]) == "bbd" and to_text(tree[1][2]) == "ad"
    assert to_text(tree[1][1]) == "(b + bbb + bb)*cc"
