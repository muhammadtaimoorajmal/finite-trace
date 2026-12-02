"""The data structure shared by every machine: ε-NFA, DFA and minimized DFA."""
from dataclasses import dataclass, field

EPS = "ε"     # label of an ε-move (a move that reads no input)
EMPTY = "∅"   # the empty set of states (in a DFA: the dead state)


@dataclass
class Automaton:
    states: list    # state names in display order, e.g. ["q0", "q1", ...]
    alphabet: list  # input symbols, e.g. ["a", "b", "c", "d"]
    start: str
    finals: set
    delta: dict = field(default_factory=dict)  # (state, symbol) -> set of next states

    def add(self, src, symbol, dst):
        """Add the transition src --symbol--> dst."""
        self.delta.setdefault((src, symbol), set()).add(dst)

    def next(self, state, symbol):
        """All states reachable from `state` on `symbol` (an empty set if none)."""
        return self.delta.get((state, symbol), set())

    def symbols(self):
        """Table columns: the alphabet, plus ε if the machine has ε-moves."""
        has_eps = any(symbol == EPS for _, symbol in self.delta)
        return self.alphabet + ([EPS] if has_eps else [])

    def edges(self):
        """Every transition as (src, symbol, dst), in a stable order."""
        for src in self.states:
            for symbol in self.symbols():
                for dst in sorted(self.next(src, symbol), key=self.states.index):
                    yield src, symbol, dst

    def show(self, states):
        """A set of states as text, e.g. {q1, q29}; ∅ for the empty set."""
        return set_name(states, self.states)

    def table(self, extra=None):
        """Transition table rows. → marks the start state, * marks final states, — means no move.

        `extra` adds columns, e.g. {"NFA states": {"A": "{q0, q1}", ...}}.
        """
        rows = []
        for state in self.states:
            mark = ("→ " if state == self.start else "") + ("* " if state in self.finals else "")
            row = {"State": mark + state}
            for column, values in (extra or {}).items():
                row[column] = values[state]
            for symbol in self.symbols():
                targets = self.next(state, symbol)
                row[symbol] = ", ".join(sorted(targets, key=self.states.index)) if targets else "—"
            rows.append(row)
        return rows


def set_name(states, order):
    """Name of a set of states, e.g. {q1, q29}; the empty set is ∅."""
    if not states:
        return EMPTY
    return "{" + ", ".join(sorted(states, key=order.index)) + "}"
