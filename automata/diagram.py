"""Graphviz DOT text for a state diagram (drawn automatically for every machine).

Visual cues from the project instructions:
    start state  -> green (with an incoming start arrow)
    final states -> blue double circles
    other states -> white
    ε-moves      -> dashed arrows
Merged states (after minimization) have a thick orange border.
During an animation the current states glow yellow and the arrows just used turn yellow.
"""
from .model import EPS

GREEN, BLUE, WHITE, YELLOW, ORANGE, LINE = "#22c55e", "#60a5fa", "#ffffff", "#facc15", "#f97316", "#94a3b8"


def to_dot(machine, active=(), used=(), hide=(), path=(), merged=()):
    """Return DOT text for `machine`.

    active: states to highlight.   used: (src, symbol, dst) moves to highlight.
    hide:   states not drawn (the dead state; every missing arrow goes there).
    path:   moves taken so far; a hidden state reached by a run is drawn with these moves.
    merged: states made by merging equivalent states (drawn with a thick orange border).
    """
    out = [
        "digraph {",
        '  rankdir=LR; bgcolor="transparent"; nodesep=0.3; ranksep=0.45;',
        f'  node [shape=circle, style=filled, fillcolor="{WHITE}", color="{LINE}", '
        'fontname="Helvetica", fontsize=13, fontcolor="#0f172a"];',
        f'  edge [color="{LINE}", fontcolor="#e2e8f0", fontname="Helvetica", fontsize=13, arrowsize=0.7];',
        f'  start [shape=point, width=0.12, color="{GREEN}"];',
        f'  start -> "{machine.start}" [color="{GREEN}", penwidth=2];',
    ]
    for s in machine.states:
        if s in hide and s not in active:
            continue
        attrs = []
        if s in machine.finals:
            attrs += ["shape=doublecircle", f'fillcolor="{BLUE}"']
        if s == machine.start:
            attrs.append(f'fillcolor="{GREEN}"')
        if s in merged:
            attrs += [f'color="{ORANGE}"', "penwidth=4"]
        if s in active:
            attrs += [f'fillcolor="{YELLOW}"', 'color="#fde047"', "penwidth=4"]
        out.append(f'  "{s}" [{", ".join(attrs)}];')

    # One arrow per (src, dst) pair, labelled with all its symbols, e.g. "a, b".
    arrows = {}
    for src, symbol, dst in machine.edges():
        move = (src, symbol, dst)
        if (src not in hide and dst not in hide) or move in used or move in path:
            arrows.setdefault((src, dst), []).append(symbol)
    for (src, dst), symbols in arrows.items():
        attrs = [f'label=" {", ".join(symbols)} "']
        if symbols == [EPS]:
            attrs.append("style=dashed")
        if any((src, symbol, dst) in used for symbol in symbols):
            attrs += [f'color="{YELLOW}"', f'fontcolor="{YELLOW}"', "penwidth=3"]
        out.append(f'  "{src}" -> "{dst}" [{", ".join(attrs)}];')
    out.append("}")
    return "\n".join(out)
