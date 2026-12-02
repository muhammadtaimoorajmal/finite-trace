"""Step 1: check a regular expression and turn it into a syntax tree.

Textbook notation (as used in class):
    a + b    union (OR)
    a*       Kleene star (zero or more times)
    ab       concatenation (symbols written side by side)
    ε        the empty string (Λ is also accepted)
Precedence: * binds tightest, then concatenation, then +.  Example: ab* + c = (a(b*)) + c

The syntax tree uses tuples:
    ("symbol", "a")   ("eps",)   ("concat", left, right)   ("union", left, right)   ("star", inner)
"""

PROJECT_RE = "(b + bbb + bb)* cc + ad + bbd"  # Project 29: the only expression this program accepts
LANGUAGE = "b*cc ∪ {ad, bbd}"                 # the set of strings it describes
EMPTY = "εΛ"                                   # symbols that mean the empty string


class RegexError(ValueError):
    """The input is not a valid regular expression (the message says what and where)."""


class NotProjectRegex(ValueError):
    """The input is a valid regular expression, but not the Project 29 one."""


def tokenize(text):
    """Return (character, position) pairs, skipping spaces. Positions start at 1."""
    tokens = []
    for pos, ch in enumerate(text, start=1):
        if ch.isspace():
            continue
        if ch not in "+*()" and ch not in EMPTY and not (ch.isascii() and ch.isalnum()):
            raise RegexError(f"Invalid symbol '{ch}' at position {pos}. "
                             "Allowed: letters, digits, ε, and the operators + * ( )")
        tokens.append((ch, pos))
    return tokens


def validate(text):
    """Raise RegexError with a clear, position-based message if the expression is malformed."""
    if not text.strip():
        raise RegexError("Please enter a regular expression.")
    open_parens = []          # positions of '(' that are not closed yet
    prev, prev_pos = None, 0  # the previous token and its position
    # One pass from left to right: like a compiler's syntax check, each token is judged by the one before it.
    for ch, pos in tokenize(text):
        if ch == "(":
            open_parens.append(pos)
        elif ch == ")":
            if not open_parens:
                raise RegexError(f"Unmatched closing parenthesis at position {pos}.")
            if prev == "(":
                raise RegexError(f"Empty parentheses '()' at position {prev_pos}.")
            if prev == "+":
                raise RegexError(f"'+' at position {prev_pos} has no right operand.")
            open_parens.pop()
        elif ch == "+":
            if prev == "+":
                raise RegexError(f"Invalid repetition '++' at position {pos}: '+' needs an expression on both sides.")
            if prev in (None, "("):
                raise RegexError(f"'+' at position {pos} has no left operand.")
        elif ch == "*" and prev in (None, "(", "+"):
            raise RegexError(f"Invalid repetition: '*' at position {pos} has nothing to repeat.")
        prev, prev_pos = ch, pos
    if prev == "+":
        raise RegexError(f"'+' at position {prev_pos} has no right operand.")
    if open_parens:  # the input ended while a '(' was still open
        raise RegexError(f"Missing closing parenthesis at position {len(text.rstrip())} "
                         f"(the '(' at position {open_parens[-1]} is never closed).")


class Parser:
    """Recursive descent parser: one method per precedence level.

    union  := concat ('+' concat)*      lowest precedence
    concat := star star*                symbols side by side
    star   := atom '*'*                 highest precedence
    atom   := symbol | ε | '(' union ')'
    """

    def __init__(self, text):
        self.tokens = [ch for ch, _ in tokenize(text)]
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def take(self):
        self.i += 1
        return self.tokens[self.i - 1]

    def union(self):
        node = self.concat()
        while self.peek() == "+":
            self.take()
            node = ("union", node, self.concat())
        return node

    def concat(self):
        node = self.star()
        # There is no concatenation symbol: anything that is not '+', ')' or the end continues it.
        while self.peek() not in (None, "+", ")"):
            node = ("concat", node, self.star())
        return node

    def star(self):
        node = self.atom()
        while self.peek() == "*":
            self.take()
            node = ("star", node)
        return node

    def atom(self):
        ch = self.take()
        if ch == "(":
            node = self.union()
            self.take()  # the matching ')'
            return node
        return ("eps",) if ch in EMPTY else ("symbol", ch)


def parse(text):
    """Validate the expression, then return its syntax tree."""
    validate(text)
    return Parser(text).union()


def parse_project(text):
    """Accept only the Project 29 expression (spaces ignored) and return its syntax tree.

    A malformed expression raises RegexError; any other valid expression raises NotProjectRegex.
    """
    tree = parse(text)
    if "".join(text.split()) != "".join(PROJECT_RE.split()):
        raise NotProjectRegex(f"'{text.strip()}' is a valid regular expression, but this program is built "
                              f"only for Project 29: {PROJECT_RE}")
    return tree


def to_text(node):
    """Write a syntax tree back as a regular expression, with brackets only where needed."""
    level = {"union": 1, "concat": 2, "star": 3, "symbol": 3, "eps": 3}

    def wrap(child, need):
        text = to_text(child)
        return f"({text})" if level[child[0]] < need else text

    kind = node[0]
    if kind == "symbol":
        return node[1]
    if kind == "eps":
        return "ε"
    if kind == "star":
        return wrap(node[1], 3) + "*"
    if kind == "concat":
        return wrap(node[1], 2) + wrap(node[2], 2)
    return f"{to_text(node[1])} + {to_text(node[2])}"
