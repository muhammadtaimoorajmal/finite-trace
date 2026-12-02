"""FiniteTrace: RE -> ε-NFA (Thompson) -> DFA (subset construction) -> minimized DFA.

Run with:  python -m streamlit run app.py
All algorithms are in the automata/ folder; this file only shows the results.
"""
import streamlit as st

from automata.diagram import to_dot
from automata.model import EMPTY, EPS
from automata.regex import LANGUAGE, PROJECT_RE, NotProjectRegex, RegexError, parse_project, to_text
from automata.subset import subset_construction
from automata.thompson import thompson

st.set_page_config(page_title="FiniteTrace · Project 29", page_icon="🔁", layout="wide")
st.markdown("""
<style>
.hero {padding:1.3rem 1.6rem; border-radius:16px; margin-bottom:1rem;
       background:linear-gradient(135deg,#0e7490 0%,#1e293b 60%); border:1px solid #155e75;}
.hero h1 {margin:0; font-size:2rem;} .hero p {margin:.3rem 0 0; color:#cbd5e1;}
.re {font-family:monospace; font-size:1.15rem; color:#facc15;}
</style>""", unsafe_allow_html=True)

st.markdown(f"""<div class="hero"><h1>🔁 FiniteTrace</h1>
<p>Regular Expression → ε-NFA (Thompson's Construction) → DFA (Subset Construction) → Minimized DFA</p>
<p><b>Project 29</b> · Muhammad Taimoor Ajmal · RE: <span class="re">{PROJECT_RE}</span>
 · Language: <span class="re">{LANGUAGE}</span></p></div>""",
            unsafe_allow_html=True)


def plain(text):
    """Show \\ and * in a message as typed (Streamlit would treat them as formatting)."""
    return text.replace("\\", "\\\\").replace("*", r"\*")


def table(rows, where=st, wide=None):
    """Show a list of dicts as a table tall enough for every row; `wide` names a column to make large."""
    config = {wide: st.column_config.TextColumn(width="large")} if wide else None
    where.dataframe(rows, hide_index=True, width="stretch", height=35 * (len(rows) + 1) + 3, column_config=config)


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
eps_moves = sum(len(t) for (_, x), t in nfa.delta.items() if x == EPS)
moves = sum(len(t) for t in nfa.delta.values())
st.success(plain(f"Project 29 regular expression accepted, read as: {to_text(tree)}"))
c = st.columns(4)
c[0].metric("Alphabet Σ", "{" + ", ".join(nfa.alphabet) + "}")
c[1].metric("ε-NFA states", len(nfa.states), help=f"{moves} transitions, of which {eps_moves} are ε-moves")
c[2].metric("DFA states", len(dfa.states), help="including the dead state ∅")
c[3].metric("Final DFA states", len(dfa.finals))
show_dead = st.toggle("Draw the dead state ∅ in the DFA diagrams", False,
                      help="Every move that is not drawn goes to the dead state ∅.")
hide = set() if show_dead else {EMPTY}
st.caption("Diagram colours: 🟢 start state · 🔵 final state (double circle) · ⚪ normal state · "
           "dashed arrow = ε-move")

tab_nfa, tab_dfa = st.tabs(["① RE → ε-NFA (Thompson's Construction)", "② ε-NFA → DFA (Subset Construction)"])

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
