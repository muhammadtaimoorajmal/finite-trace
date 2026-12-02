"""Step 5: the string simulation module.

A DFA reads the string one symbol at a time: from the current state it follows the single arrow
labelled with that symbol. After the last symbol, the string is accepted if the DFA is in a final state.
Every step is recorded so it can be printed, e.g.  A --b--> C,  then "EGI is Final State → String Accepted".
"""


def check_word(dfa, word):
    """Return an error message if the word uses a symbol outside the alphabet, else None."""
    for ch in word:
        if ch not in dfa.alphabet:
            return (f"String Rejected: '{word}' contains '{ch}', which is not in the alphabet "
                    f"{{{', '.join(dfa.alphabet)}}}.")
    return None


def run(dfa, word):
    """The states visited: the start state, then the state after each symbol."""
    path = [dfa.start]
    for symbol in word:
        (state,) = dfa.next(path[-1], symbol)  # a DFA has exactly one next state
        path.append(state)
    return path


def accepts(dfa, word):
    """True if the DFA ends in a final state after reading the word."""
    return run(dfa, word)[-1] in dfa.finals


def trace(dfa, word):
    """Each transition step and the result, in the format of the project instructions."""
    path = run(dfa, word)
    lines = [f"{path[i]} --{symbol}--> {path[i + 1]}" for i, symbol in enumerate(word)]  # one line per symbol
    last = path[-1]
    if last in dfa.finals:  # the acceptance condition: the DFA stops in a final state
        lines.append(f"{last} is Final State → String Accepted")
    else:
        lines.append(f"{last} is not a Final State → String Rejected")
    return lines
