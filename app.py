"""FiniteTrace: RE -> ε-NFA (Thompson) -> DFA (subset construction) -> minimized DFA.

Run with:  python -m streamlit run app.py
All algorithms are in the automata/ folder; this file only shows the results.
"""
import time

import pandas as pd
import streamlit as st

from automata.diagram import to_dot
from automata.minimize import hopcroft, merge, ordered_states, partition_method, table_filling
from automata.model import EMPTY, EPS
from automata.regex import LANGUAGE, PROJECT_RE, NotProjectRegex, RegexError, parse_project, to_text
from automata.simulate import accepts, check_word, run, trace
from automata.subset import subset_construction
from automata.thompson import thompson

DELAY = 1.2  # seconds per animation step

st.set_page_config(page_title="FiniteTrace · Project 29", page_icon="🔁", layout="wide")
st.markdown("""
<style>
.hero {padding:1.3rem 1.6rem; border-radius:16px; margin-bottom:1rem;
       background:linear-gradient(135deg,#0e7490 0%,#1e293b 60%); border:1px solid #155e75;}
.hero h1 {margin:0; font-size:2rem;} .hero p {margin:.3rem 0 0; color:#cbd5e1;}
.re {font-family:monospace; font-size:1.15rem; color:#facc15;}
.tape span {display:inline-block; min-width:2.2rem; padding:.45rem .6rem; margin:2px; text-align:center;
            border-radius:8px; background:#1e293b; border:1px solid #334155; font-family:monospace; font-size:1.1rem;}
.tape .done {color:#64748b;} .tape .now {background:#facc15; color:#0f172a; font-weight:700;}
</style>""", unsafe_allow_html=True)

st.markdown(f"""<div class="hero"><h1>🔁 FiniteTrace</h1>
<p>Regular Expression → ε-NFA (Thompson's Construction) → DFA (Subset Construction) → Minimized DFA</p>
<p><b>Project 29</b> · Muhammad Taimoor Ajmal · RE: <span class="re">{PROJECT_RE}</span>
 · Language: <span class="re">{LANGUAGE}</span></p></div>""",
            unsafe_allow_html=True)


def plain(text):
    """Show \\ and * in a message as typed (Streamlit would treat them as formatting)."""
    return text.replace("\\", "\\\\").replace("*", r"\*")


def table(rows, where=st, wide=None, highlight=()):
    """Show a list of dicts as a table tall enough for every row.

    wide: a column to make large.  highlight: states whose rows are shaded (merged states).
    """
    config = {wide: st.column_config.TextColumn(width="large")} if wide else None
    data = pd.DataFrame(rows)
    if highlight:
        shade = "background-color: #fde68a; color: #0f172a"
        data = data.style.apply(lambda r: [shade if r.iloc[0].lstrip("→* ") in highlight else ""] * len(r), axis=1)
    where.dataframe(data, hide_index=True, width="stretch", height=35 * (len(rows) + 1) + 3, column_config=config)


def player(key, last, frame):
    """Reset / Back / Play / Next buttons; frame(i) draws step i (0 .. last).

    While playing, Streamlit re-runs only this part of the page every DELAY seconds.
    """
    ss = st.session_state
    if key not in ss:
        ss[key] = {"pos": 0, "play": False, "t": 0.0}

    def go(pos=None, play=None):
        s = ss[key]
        if pos is not None:
            s["pos"] = max(0, min(last, pos))
        if play is not None:
            s["play"] = play
        s["t"] = time.monotonic()

    def panel(timed):
        s = ss[key]
        if s["play"] != timed:
            st.rerun()  # Play/Pause was pressed: rebuild this part with or without the timer
        if timed and time.monotonic() - s["t"] >= DELAY * 0.9:
            go(pos=s["pos"] + 1)  # the timer fired: next step
        if s["play"] and s["pos"] >= last:
            go(play=False)  # reached the end: stop
            st.rerun()
        pos = s["pos"]
        b = st.columns(4)
        b[0].button("⏮ Reset", key=key + "r", on_click=go, kwargs={"pos": 0, "play": False}, width="stretch")
        b[1].button("◀ Back", key=key + "b", on_click=go, kwargs={"pos": pos - 1, "play": False}, width="stretch")
        if s["play"]:
            b[2].button("⏸ Pause", key=key + "p", on_click=go, kwargs={"play": False}, width="stretch")
        else:
            b[2].button("▶ Play", key=key + "p", on_click=go, type="primary", width="stretch",
                        kwargs={"pos": 0 if pos >= last else pos, "play": True})
        b[3].button("Next ▶", key=key + "n", on_click=go, kwargs={"pos": pos + 1, "play": False}, width="stretch")
        frame(pos)

    st.fragment(panel, run_every=DELAY if ss[key]["play"] else None)(ss[key]["play"])


def animate(machine, name, word, hide):
    """Animate `machine` reading `word`: the current state glows yellow, the arrow just used turns yellow.

    hide: states not drawn (the dead state), unless the run reaches them.
    """
    path = run(machine, word)
    lines = trace(machine, word)
    st.markdown(f"#### Animation: {name} reading “{word or 'ε'}”")

    def frame(i):
        tape = "".join(f'<span class="{"done" if j < i else "now" if j == i else ""}">{ch}</span>'
                       for j, ch in enumerate(word)) or "<span>ε</span>"
        st.markdown(f'<div class="tape">{tape}</div>', unsafe_allow_html=True)
        st.caption(f"Step {i} of {len(word)}" + (" · finished" if i == len(word) else " · yellow box = next symbol"))
        moves = {(path[j], x, path[j + 1]) for j, x in enumerate(word[:i])}  # every move taken so far
        used = {(path[i - 1], word[i - 1], path[i])} if i else set()        # the move just taken
        st.graphviz_chart(to_dot(machine, {path[i]}, used, hide, moves), width="content")
        log, verdict = st.columns([3, 2])
        steps_so_far = lines[:i] + (lines[-1:] if i == len(word) else [])
        log.code("\n".join(steps_so_far) or f"Start: {machine.start}", language=None)
        if i == len(word):
            (verdict.success if accepts(machine, word) else verdict.error)(lines[-1])

    player(f"{name}:{word}", len(word), frame)


def use(expression):
    """Button callback: put an expression into the input box."""
    st.session_state.regex = expression


# ---------------------------------------------------------------- input and validation
st.session_state.setdefault("regex", PROJECT_RE)
box, button = st.columns([5, 1], vertical_alignment="bottom")
text = box.text_input("Regular expression ( + means OR, * means repeat, ε is the empty string ); "
                      "press Enter to check", key="regex")
button.button("Reset to Project 29", on_click=use, args=(PROJECT_RE,), width="stretch")

try:
    tree = parse_project(text)
except RegexError as error:
    st.error(plain(f"Invalid Regular Expression: {error}"))
    st.stop()
except NotProjectRegex as error:
    st.warning(plain(f"Not allowed: {error}"))
    st.stop()

nfa, steps = thompson(tree)
dfa, subsets, subset_steps = subset_construction(nfa)
groups, marked = table_filling(dfa)
groups_p, rounds = partition_method(dfa)
groups_h, hopcroft_steps = hopcroft(dfa)
small, merged_name = merge(dfa, groups)
merged_groups = [g for g in groups if len(g) > 1]
merged_old = {s for g in merged_groups for s in g}
eps_moves = sum(len(t) for (_, x), t in nfa.delta.items() if x == EPS)
moves = sum(len(t) for t in nfa.delta.values())
st.success(plain(f"Project 29 regular expression accepted, read as: {to_text(tree)}"))
c = st.columns(4)
c[0].metric("Alphabet Σ", "{" + ", ".join(nfa.alphabet) + "}")
c[1].metric("ε-NFA states", len(nfa.states), help=f"{moves} transitions, of which {eps_moves} are ε-moves")
c[2].metric("DFA states", len(dfa.states), help="including the dead state ∅")
c[3].metric("Minimized DFA states", len(small.states), delta=f"-{len(dfa.states) - len(small.states)}",
            delta_color="inverse", help="including the dead state ∅")
show_dead = st.toggle("Draw the dead state ∅ in the DFA diagrams", False,
                      help="Every move that is not drawn goes to the dead state ∅.")
hide = set() if show_dead else {EMPTY}
st.caption("Diagram colours: 🟢 start state · 🔵 final state (double circle) · ⚪ normal state · "
           "dashed arrow = ε-move · 🟠 border = merged state")

tab_nfa, tab_dfa, tab_min, tab_sim, tab_io, tab_theory = st.tabs([
    "① RE → ε-NFA (Thompson's Construction)", "② ε-NFA → DFA (Subset Construction)",
    "③ DFA Minimization (Table-Filling, Partition, Hopcroft)", "④ String Simulation", "⑤ Input and Output",
    "⑥ Theory and Code"])

# ---------------------------------------------------------------- ① Thompson's construction
with tab_nfa:
    st.subheader("Thompson's Construction")
    st.markdown("""Every part of the expression becomes a small NFA with **one start and one final state**;
the parts are joined with **ε-moves**:
* **Symbol a:** s --a--> f
* **Concatenation R S:** final of R --ε--> start of S
* **Union R + S:** new start --ε--> both parts; both finals --ε--> new final
* **Kleene star R\\*:** new start --ε--> R and --ε--> new final (skip); final of R --ε--> start of R (repeat)
  and --ε--> new final""")
    st.markdown(f"**Intermediate steps** ({len(steps)} fragments, built from the inside out; "
                "states are numbered in the order they are created)")
    table(steps, wide="Transitions added")
    st.markdown(f"**ε-NFA state diagram:** {len(nfa.states)} states, start **{nfa.start}**, "
                f"final **{', '.join(sorted(nfa.finals))}**")
    st.graphviz_chart(to_dot(nfa), width="stretch")
    st.markdown("**ε-NFA transition table** (→ start, * final, — no move; the ε column holds the ε-moves)")
    table(nfa.table())

# ---------------------------------------------------------------- ② subset construction
with tab_dfa:
    st.subheader("Subset Construction")
    st.markdown("""Each DFA state is the **set of NFA states** the NFA can be in at the same time.
* **ε-closure(T):** every NFA state reachable from T using only ε-moves (T included)
* **move(T, x):** every NFA state reachable from T by one move on x

**1.** Start state **A = ε-closure({q0})**.  **2.** For each DFA state T and symbol x: **U = ε-closure(move(T, x))**.
**3.** A set not seen before becomes a new DFA state; the empty set **∅** is the dead state.
**4.** A DFA state is **final** if its set contains the NFA final state.""")
    st.info(f"Start state:  A = ε-closure({{{nfa.start}}}) = {subsets['A']}")
    useful = [row for row in subset_steps if row["move(T, x)"] != EMPTY]
    st.markdown(f"**Computing the transitions** ({len(useful)} moves that are not empty; "
                "every other move leads to the dead state ∅)")
    table(useful, wide="ε-closure(move)")
    with st.expander(f"Show all {len(subset_steps)} computations, including the moves to ∅"):
        table(subset_steps, wide="ε-closure(move)")

    final_nfa = ", ".join(sorted(nfa.finals))
    st.markdown("**DFA states as subsets of NFA states**")
    table([{"DFA state": ("→ " if s == dfa.start else "") + ("* " if s in dfa.finals else "") + s,
            "NFA states (subset)": subsets[s],
            "Final?": f"Yes (contains {final_nfa})" if s in dfa.finals else "No"} for s in dfa.states],
          wide="NFA states (subset)")
    st.success(f"Start state: {dfa.start}.  Final states: {', '.join(sorted(dfa.finals))}, because each of "
               f"their subsets contains the NFA final state {final_nfa}.  ∅ is the dead state.")
    st.markdown("**DFA transition table** (→ start, * final)")
    table(dfa.table())
    st.markdown(f"**DFA state diagram:** {len(dfa.states)} states" +
                ("" if show_dead else " (the dead state ∅ is not drawn; every missing move goes to ∅)"))
    st.graphviz_chart(to_dot(dfa, hide=hide), width="content")

# ---------------------------------------------------------------- ③ minimization
with tab_min:
    st.subheader("DFA Minimization, done by hand in three ways")
    st.markdown("""Two states are **equivalent** if, for every input string, both end in a final state or both do not.
Equivalent states can be **merged** into one state. No library is used: all three methods are written in
`automata/minimize.py`, and the program checks that they agree.""")
    order = ordered_states(dfa)
    tf, pm, hc = st.tabs(["Table-Filling Method", "Partition Method", "Hopcroft's Algorithm"])

    with tf:
        st.markdown("""**Round 0:** mark every pair where one state is final and the other is not.
**Round k:** mark a pair if some symbol sends it to a pair marked in an earlier round.
**Stop** when a round marks nothing new: every unmarked pair (≡) is equivalent.""")
        grid = []
        for i, p in enumerate(order[1:], start=1):
            row = {"": p}
            for j, q in enumerate(order[:-1]):
                row[q] = "" if j >= i else (f"X{marked[(p, q)][0]}" if (p, q) in marked else "≡")
            grid.append(row)
        st.markdown("**Distinguishability table** (Xk = marked in round k, ≡ = never marked, so equivalent)")
        table(grid)
        last = max(r for r, _ in marked.values())
        for rnd in range(last + 1):
            pairs = sorted((pq for pq, (r, _) in marked.items() if r == rnd), key=lambda pq: (order.index(pq[1]), order.index(pq[0])))
            with st.expander(f"Round {rnd}: {len(pairs)} pairs marked"):
                table([{"Pair": f"({q}, {p})", "Reason": marked[(p, q)][1]} for p, q in pairs], wide="Reason")
        same = [f"({q}, {p})" for i, p in enumerate(order) for q in order[:i] if (p, q) not in marked]
        st.info(f"Round {last + 1}: no new pair can be marked, so the algorithm stops.  "
                f"Unmarked (equivalent) pairs: {', '.join(same)}.")

    with pm:
        st.markdown("""**P0:** split the states into two groups: non-final and final.
**Each round:** for every state, write the group its next state belongs to on each symbol. States in the same
group that go to **different groups** are split apart. **Stop** when no group splits.""")
        for k, rnd in enumerate(rounds):
            names = "   ".join(f"G{i + 1} = {{{', '.join(g)}}}" for i, g in enumerate(rnd["groups"]))
            st.markdown(f"**P{k}:** {names}")
            with st.expander(f"Where each state goes in P{k} (group of the next state on each symbol)"):
                table(rnd["rows"])
        st.info(f"P{len(rounds)} would be the same as P{len(rounds) - 1}: no group splits, so the algorithm stops.")

    with hc:
        st.markdown("""**Hopcroft's algorithm, O(n log n):** the same idea as the Partition method, but it works
**backwards** with a **worklist of splitters**. Start with groups {non-final}, {final} and put the smaller one in
the worklist. Take a splitter group A and a symbol x: the states whose x-move lands in A are split away from the
other states of their group. When a group splits, only its **smaller half** is added to the worklist (or both
halves, if the group was still waiting), which is what makes it O(n log n). **Stop** when the worklist is empty.""")
        splits = [row for row in hopcroft_steps if row["Split"] != "no split"]
        st.markdown(f"**Steps that split a group** ({len(splits)} of {len(hopcroft_steps)} splitter checks)")
        table(splits, wide="Split")
        with st.expander(f"Show all {len(hopcroft_steps)} splitter checks"):
            table(hopcroft_steps, wide="Split")
        st.info("The worklist is empty, so the algorithm stops.  Final groups: " +
                "   ".join(f"{{{', '.join(g)}}}" for g in groups_h))

    same_groups = sorted(map(sorted, groups)) == sorted(map(sorted, groups_p)) == sorted(map(sorted, groups_h))
    merged_text = "; ".join(f"{', '.join(g)} → {merged_name[g[0]]}" for g in merged_groups) or "none"
    (st.success if same_groups else st.error)(
        f"All three methods give the same groups: {same_groups}.  Merged: {merged_text}.  "
        f"The DFA goes from {len(dfa.states)} to {len(small.states)} states.")

    before, after = st.columns(2)
    before.markdown("**Before minimization** (merged states highlighted)")
    table(dfa.table(), before, highlight=merged_old)
    after.markdown("**After minimization**")
    table(small.table(), after, highlight={merged_name[g[0]] for g in merged_groups})
    table([{"Old states": ", ".join(g), "New state": merged_name[g[0]],
            "Reason": "equivalent: no string can tell them apart (never marked, never split)"
            if len(g) > 1 else "distinguishable from every other state"} for g in groups], wide="Reason")
    st.markdown(f"**Minimized DFA state diagram:** {len(small.states)} states" +
                ("" if show_dead else " (the dead state ∅ is not drawn; every missing move goes to ∅)"))
    st.graphviz_chart(to_dot(small, hide=hide, merged={merged_name[g[0]] for g in merged_groups}), width="content")

# ---------------------------------------------------------------- ④ string simulation
with tab_sim:
    st.subheader("String Simulation")
    st.markdown("""Enter a string to test it on the DFA. The DFA reads it **one symbol at a time**, following the single
arrow for that symbol; the string is **accepted** if the DFA ends in a final state. Each step is shown as
`state --symbol--> next state`.""")
    with st.form("string_form", border=False):
        box, button = st.columns([5, 1], vertical_alignment="bottom")
        word = box.text_input("Test string (letters a, b, c, d; leave empty or type ε for the empty string)",
                              "bbd").strip()
        button.form_submit_button("Run ▶", type="primary", width="stretch")
    word = "" if word in ("ε", "Λ") else word  # both symbols mean the empty string, as in the RE
    choice = st.radio("Run it on", ["Minimized DFA", "DFA (before minimization)"], horizontal=True)
    machine = small if choice == "Minimized DFA" else dfa
    if error := check_word(machine, word):
        st.error(plain(error))
    else:
        animate(machine, choice, word, hide)

    st.markdown("#### Test multiple strings")
    raw = st.text_area("One string per line (write ε for the empty string); press Ctrl+Enter to apply",
                       "cc\nbcc\nbbbbcc\nad\nbbd\nbd\nbbbd\nabb\nε", height=220)
    results = []
    for line in filter(str.strip, raw.splitlines()):
        test = "" if line.strip() in ("ε", "Λ") else line.strip()
        if error := check_word(small, test):
            st.error(plain(error))
            continue
        results.append({"String": test or "ε", "Result": "✅ Accepted" if accepts(small, test) else "❌ Rejected",
                        "Path in the minimized DFA": " → ".join(run(small, test)),
                        "DFA agrees": "yes" if accepts(dfa, test) == accepts(small, test) else "NO"})
    if results:
        table(results, wide="Path in the minimized DFA")
        with st.expander("Show every step for each string (minimized DFA)"):
            for row in results:
                test = "" if row["String"] == "ε" else row["String"]
                st.markdown(f"**{row['String']}**")
                st.code("\n".join(trace(small, test)), language=None)

# ---------------------------------------------------------------- ⑤ input and output example
with tab_io:
    st.subheader("Input and Output Example")
    st.markdown("The example in the format of the project instructions, for the test string entered in tab ④.")
    st.markdown("**Example Input**")
    st.code(f"Regular Expression: {PROJECT_RE}\nTest String: {word or 'ε'}", language=None)
    st.markdown("**Example Output**")
    with st.expander(f"NFA Transition Table ({len(nfa.states)} states, with ε-moves)"):
        table(nfa.table())
    st.markdown(f"**DFA Transition Table** ({len(dfa.states)} states)")
    table(dfa.table())
    st.markdown(f"**Minimized DFA Table** ({len(small.states)} states)")
    table(small.table(), highlight={merged_name[g[0]] for g in merged_groups})
    if error := check_word(small, word):
        st.error(plain(f"String Result: Rejected. {error}"))
    else:
        st.code("\n".join(trace(small, word)), language=None)
        (st.success if accepts(small, word) else st.error)(
            f"String Result: {'Accepted' if accepts(small, word) else 'Rejected'}")

# ---------------------------------------------------------------- ⑥ theory and code
with tab_theory:
    st.subheader("Theoretical Background")
    st.markdown(f"""* **Regular expression (RE):** a formula for a language built from symbols, ε, union (`+`),
  concatenation (side by side) and Kleene star (`*`). Project 29 describes the language {plain(LANGUAGE)}.
* **ε-NFA:** a 5-tuple (Q, Σ, δ, q0, F) where δ(q, x) is a *set* of states and ε-moves change state without
  reading a symbol. A string is accepted if *some* path ends in a final state.
* **DFA:** a 5-tuple (Q, Σ, δ, q0, F) where δ(q, x) is *exactly one* state and there are no ε-moves.
* **ε-closure(T):** all states reachable from the states in T using ε-moves only.
* **Equivalent states:** p and q are equivalent if every string leads both to a final state or both to a
  non-final state. Merging them does not change the language.
* **Kleene's theorem:** RE, NFA and DFA describe exactly the same languages (the regular languages), so every
  stage of this program keeps the language {plain(LANGUAGE)} unchanged; the tests check this on every string
  up to length 7.

**State explosion:** a DFA built from an NFA with n states can have up to 2ⁿ states. Here the ε-NFA has
{len(nfa.states)} states, so up to 2^{len(nfa.states)} subsets are possible, but Subset Construction only
creates the subsets that can actually be reached: {len(dfa.states)} DFA states. Minimization then removes the
redundancy that remains: {len(dfa.states)} → {len(small.states)} states.""")
    st.subheader("Connection Between Theory and Implementation")
    st.markdown("Each automata concept from class and the function in the code that implements it "
                "(all in the `automata/` folder, with comments that explain the logic).")
    concepts = [
        {"Automata concept": "Regular expression syntax check", "Code": "regex.validate()",
         "How it is implemented": "Scans the expression symbol by symbol, keeps a stack of open parentheses and "
                                  "checks where each operator stands; reports the exact position, like the "
                                  "syntax analysis phase of a compiler."},
        {"Automata concept": "Operator precedence (* > concatenation > +)", "Code": "regex.Parser",
         "How it is implemented": "Recursive descent: union() calls concat(), which calls star(), which calls "
                                  "atom(), so * binds tightest and + binds loosest."},
        {"Automata concept": "Thompson's Construction (RE → ε-NFA)", "Code": "thompson.thompson()",
         "How it is implemented": "build() works bottom-up on the syntax tree; every node returns a fragment "
                                  "(start, final) made with the symbol, concatenation, union or star rule, "
                                  "joined by ε-moves. Every step is recorded."},
        {"Automata concept": "ε-closure", "Code": "subset.epsilon_closure()",
         "How it is implemented": "Depth-first search with a stack that follows only ε-moves, starting from "
                                  "the given states (which are included)."},
        {"Automata concept": "move(T, x)", "Code": "subset.move()",
         "How it is implemented": "Collects every state reachable from any state in T by one move on x."},
        {"Automata concept": "DFA states are subsets of NFA states", "Code": "subset.subset_construction()",
         "How it is implemented": "Each DFA state is a frozenset of NFA states used as a dictionary key, so the "
                                  "same subset is never created twice; a queue processes new subsets until none "
                                  "remain. The empty set becomes the dead state ∅."},
        {"Automata concept": "Final DFA states", "Code": "subset.subset_construction()",
         "How it is implemented": "A subset is final if it contains a final state of the NFA."},
        {"Automata concept": "State equivalence: Table-Filling", "Code": "minimize.table_filling()",
         "How it is implemented": "Round 0 marks (final, non-final) pairs; each later round marks a pair whose "
                                  "moves lead to a pair marked earlier; unmarked pairs are equivalent."},
        {"Automata concept": "State equivalence: Partition", "Code": "minimize.partition_method()",
         "How it is implemented": "Starts with {non-final}, {final} and splits a group whenever its states go "
                                  "to different groups on some symbol, until nothing splits."},
        {"Automata concept": "State equivalence: Hopcroft's algorithm", "Code": "minimize.hopcroft()",
         "How it is implemented": "A worklist of splitter groups: the states whose move on x lands in the "
                                  "splitter are split from the rest of their group; only the smaller half of a "
                                  "split is queued, giving O(n log n)."},
        {"Automata concept": "Merging equivalent states", "Code": "minimize.merge()",
         "How it is implemented": "One new state per group (E, G, I → EGI); its moves are taken from any member, "
                                  "because all members agree."},
        {"Automata concept": "String acceptance", "Code": "simulate.run() and simulate.trace()",
         "How it is implemented": "Starts at the start state, follows the one arrow for each symbol, prints each "
                                  "step, and accepts only if the last state is final."},
        {"Automata concept": "State diagrams", "Code": "diagram.to_dot()",
         "How it is implemented": "Writes Graphviz DOT: start state green, final states blue double circles, "
                                  "normal states white, ε-moves dashed, merged states with an orange border."},
    ]
    # A Markdown table wraps long text, so every explanation can be read in full.
    st.markdown("| Automata concept | Code | How it is implemented |\n| --- | --- | --- |\n" + "\n".join(
        f"| {plain(r['Automata concept'])} | `{r['Code']}` | {r['How it is implemented']} |" for r in concepts))
    st.markdown("""**Why these algorithms**
* **Thompson's Construction** is systematic and always correct, and each operator adds at most two states,
  so the NFA grows only linearly with the expression.
* **Subset Construction** is the standard way to remove nondeterminism and ε-moves: one DFA state for each
  reachable set of NFA states.
* **Table-Filling** and the **Partition method** are both written by hand, easy to check on paper, and show the
  before and after evidence clearly.
* **Hopcroft's algorithm** is the fastest known DFA minimization, O(n log n): it refines the same partition but
  only re-checks the smaller half of every split. It is the algorithm named in the project brief.
* Running all three and checking that they agree makes the result more trustworthy.""")
