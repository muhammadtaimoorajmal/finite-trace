"""Step 4: DFA minimization, written by hand in two ways (no library is used).

Two states p and q are EQUIVALENT if, for every string w, reading w from p ends in a final state
exactly when reading w from q does. Equivalent states can be merged into one.

Table-Filling method (distinguishable pairs):
    Round 0: mark every pair (p, q) where one state is final and the other is not.
    Round k: mark (p, q) if some symbol x sends it to a pair marked in an earlier round.
    Stop when a round marks nothing new. Every pair left unmarked is equivalent.

Partition method (equivalence classes, the idea behind Hopcroft's algorithm):
    P0 = {non-final states}, {final states}.
    Round k: split a group if two of its states go to DIFFERENT groups on some symbol.
    Stop when no group splits. Each final group becomes one state of the minimized DFA.

Both methods must give the same groups; the program checks this.
"""
from .model import EMPTY, Automaton


def ordered_states(dfa):
    """States in display order, with the dead state ∅ last."""
    return [s for s in dfa.states if s != EMPTY] + [s for s in dfa.states if s == EMPTY]


def target(dfa, state, symbol):
    """The one next state of a DFA."""
    return next(iter(dfa.next(state, symbol)))


def table_filling(dfa):
    """Return (groups, marked). marked maps a pair (p, q) to (round, reason)."""
    states = ordered_states(dfa)
    index = {s: i for i, s in enumerate(states)}

    def pair(p, q):  # one fixed order for every pair: (later state, earlier state)
        return (p, q) if index[p] > index[q] else (q, p)

    pairs = [(p, q) for i, p in enumerate(states) for q in states[:i]]  # the lower triangle of the table
    marked = {}
    for p, q in pairs:  # round 0: the empty string tells a final and a non-final state apart
        if (p in dfa.finals) != (q in dfa.finals):
            marked[(p, q)] = (0, "one is final, the other is not")

    rnd = 0
    while True:
        rnd += 1
        new = {}  # marks of this round are kept apart so they are only used from the next round on
        for p, q in pairs:
            if (p, q) in marked:
                continue
            for x in dfa.alphabet:
                p2, q2 = target(dfa, p, x), target(dfa, q, x)
                if p2 != q2 and pair(p2, q2) in marked:  # only pairs marked in EARLIER rounds
                    new[(p, q)] = (rnd, f"on '{x}' it goes to ({pair(p2, q2)[1]}, {pair(p2, q2)[0]}), "
                                        f"marked in round {marked[pair(p2, q2)][0]}")
                    break
        if not new:  # a round with no new mark: the table is complete
            break
        marked.update(new)

    # Unmarked pairs are equivalent: collect them into groups.
    groups, done = [], set()
    for s in states:
        if s not in done:
            group = [t for t in states if t == s or (t not in done and pair(s, t) not in marked)]
            done.update(group)
            groups.append(group)
    return groups, marked


def partition_method(dfa):
    """Return (groups, rounds). rounds[k] = {"groups": [...], "rows": [...]} for P0, P1, ..."""
    states = ordered_states(dfa)
    # P0: two groups, non-final and final (an empty group is dropped).
    groups = [g for g in ([s for s in states if s not in dfa.finals], [s for s in states if s in dfa.finals]) if g]
    rounds = []
    while True:
        group_of = {s: i for i, g in enumerate(groups) for s in g}
        # For each state: the group number of the next state on every symbol (its "signature").
        rows = [{"State": s, "Group": f"G{group_of[s] + 1}",
                 **{x: f"G{group_of[target(dfa, s, x)] + 1}" for x in dfa.alphabet}} for s in states]
        rounds.append({"groups": [list(g) for g in groups], "rows": rows})
        new_groups = []
        for g in groups:  # split each group by signature, keeping the original order
            parts = {}
            for s in g:
                parts.setdefault(tuple(group_of[target(dfa, s, x)] for x in dfa.alphabet), []).append(s)
            new_groups.extend(parts.values())
        if len(new_groups) == len(groups):  # nothing split: the partition is final
            return groups, rounds
        groups = new_groups


def merge(dfa, groups):
    """Build the minimized DFA: one state per group, named by joining its members (E, G, I -> EGI)."""
    # Every old state is mapped to the name of its group; equivalent states get the same name.
    name = {s: "".join(g) if len(g) > 1 else g[0] for g in groups for s in g}
    states = [name[g[0]] for g in groups]
    small = Automaton(states, dfa.alphabet, name[dfa.start], {name[s] for s in dfa.finals})
    for g in groups:
        for x in dfa.alphabet:
            small.add(name[g[0]], x, name[target(dfa, g[0], x)])  # every member agrees
    return small, name
