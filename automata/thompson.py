"""Step 2: Thompson's construction (syntax tree -> ε-NFA).

Every part of the expression becomes a small NFA "fragment" with exactly ONE start state
and ONE final state. Fragments are built bottom-up and joined with ε-moves:

    symbol a :  s --a--> f
    ε        :  s --ε--> f
    R S      :  final of R --ε--> start of S
    R + S    :  new s --ε--> start of R and start of S;  finals of R and S --ε--> new f
    R*       :  new s --ε--> start of R and new f (skip);  final of R --ε--> start of R (repeat) and f

Why Thompson's construction: it is systematic, always correct, and each operator adds at most
two states, so the NFA grows only linearly with the size of the expression.
States are numbered q0, q1, ... in the order they are created.
"""
from .model import EPS, Automaton
from .regex import to_text


def thompson(tree):
    """Return (nfa, steps). steps lists every fragment built, in order (the intermediate steps)."""
    edges = []  # every transition, as (src, symbol, dst) with state numbers
    steps = []
    count = 0

    def new_state():
        nonlocal count
        count += 1
        return count - 1

    def build(node):
        """Build the fragment for `node`; return its (start, final)."""
        kind = node[0]
        if kind in ("symbol", "eps"):
            # Base case: two new states joined by one arrow labelled with the symbol (or ε).
            s, f = new_state(), new_state()
            own = [(s, node[1] if kind == "symbol" else EPS, f)]
            rule = "Symbol" if kind == "symbol" else "Empty string ε"
        elif kind == "concat":
            # R S: build both parts, then link R's final to S's start with ε (no new states).
            s, f1 = build(node[1])
            s2, f = build(node[2])
            own = [(f1, EPS, s2)]
            rule = "Concatenation"
        elif kind == "union":
            # R + S: a new start branches by ε into R and S; both finals join a new final by ε.
            s = new_state()
            s1, f1 = build(node[1])
            s2, f2 = build(node[2])
            f = new_state()
            own = [(s, EPS, s1), (s, EPS, s2), (f1, EPS, f), (f2, EPS, f)]
            rule = "Union"
        else:  # star
            # R*: ε from the new start to R (enter) or straight to the new final (zero times);
            # ε from R's final back to R's start (repeat) or out to the new final (stop).
            s = new_state()
            s1, f1 = build(node[1])
            f = new_state()
            own = [(s, EPS, s1), (s, EPS, f), (f1, EPS, s1), (f1, EPS, f)]
            rule = "Kleene star"
        edges.extend(own)
        # Record this fragment as one intermediate step (shown in the app's steps table).
        steps.append({
            "Step": len(steps) + 1,
            "Rule": rule,
            "Sub-expression": to_text(node),
            "Start": f"q{s}",
            "Final": f"q{f}",
            "Transitions added": ",  ".join(f"q{a} --{x}--> q{b}" for a, x, b in own),
        })
        return s, f

    # The fragment of the whole expression is the ε-NFA: its start and final are the NFA's.
    start, final = build(tree)
    alphabet = sorted({x for _, x, _ in edges if x != EPS})
    nfa = Automaton([f"q{i}" for i in range(count)], alphabet, f"q{start}", {f"q{final}"})
    for a, x, b in edges:
        nfa.add(f"q{a}", x, f"q{b}")
    return nfa, steps
