"""Step 3: subset construction (ε-NFA -> DFA).

Each DFA state stands for the SET of NFA states the NFA could be in at the same time.
    ε-closure(T): every NFA state reachable from T using only ε-moves (T included)
    move(T, x):   every NFA state reachable from T by one move on symbol x

    1. The start state A = ε-closure({start of the NFA}).
    2. For each unprocessed DFA state T and each symbol x:  U = ε-closure(move(T, x)).
    3. If U is a set not seen before, it becomes a new DFA state (B, C, ...).
       The empty set ∅ becomes the dead state: once there, no string can be accepted.
    4. A DFA state is final if its set contains a final state of the NFA.
The process stops when no new sets appear.
"""
from .model import EMPTY, Automaton, set_name


def epsilon_closure(nfa, states):
    """All states reachable from `states` by ε-moves only (depth-first search with a stack)."""
    closure, stack = set(states), list(states)  # every state is in its own ε-closure
    while stack:
        for q in nfa.next(stack.pop(), "ε"):       # follow ε-moves only, never symbol moves
            if q not in closure:                    # visit each state once (handles ε-loops of a star)
                closure.add(q)
                stack.append(q)
    return frozenset(closure)


def move(nfa, states, symbol):
    """All states reachable from `states` by exactly one move on `symbol`."""
    return frozenset(q for p in states for q in nfa.next(p, symbol))


def letter(i):
    """DFA state names: A, B, ..., Z, then S26, S27, ..."""
    return chr(ord("A") + i) if i < 26 else f"S{i}"


def subset_construction(nfa):
    """Return (dfa, subsets, steps).

    subsets maps each DFA state name to its set of NFA states (as text);
    steps lists every move / ε-closure computed, in order.
    """
    start = epsilon_closure(nfa, {nfa.start})
    names = {start: "A"}   # NFA set (frozenset) -> DFA state name
    queue = [start]        # DFA states whose transitions are not computed yet
    dfa = Automaton([], nfa.alphabet, "A", set())
    steps = []

    while queue:
        current = queue.pop(0)  # first in, first out, so states are named in order of discovery
        for symbol in nfa.alphabet:
            moved = move(nfa, current, symbol)          # where the NFA can go on this symbol...
            target = epsilon_closure(nfa, moved)        # ...plus everything reachable by ε afterwards
            new = target not in names                   # a frozenset key: the same subset is never made twice
            if new:
                # Name it with the next letter; the empty set is the dead state ∅.
                names[target] = letter(sum(1 for s in names if s)) if target else EMPTY
                queue.append(target)
            dfa.add(names[current], symbol, names[target])  # exactly one move per symbol: deterministic
            steps.append({"DFA state": names[current], "Symbol": symbol,
                          "move(T, x)": nfa.show(moved), "ε-closure(move)": nfa.show(target),
                          "Result": names[target] + ("  (new)" if new else "")})

    dfa.states = list(names.values())
    dfa.finals = {name for s, name in names.items() if s & nfa.finals}  # contains an NFA final state
    subsets = {name: set_name(s, nfa.states) for s, name in names.items()}
    return dfa, subsets, steps
