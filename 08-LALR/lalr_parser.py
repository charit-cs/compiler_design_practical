"""
Practical 8: LALR(1) Parser

Steps:
  1. Augment the grammar and compute FIRST sets.
  2. Build the canonical LR(1) item sets.
  3. Find states with the same LR(0) core (same items, ignoring lookaheads).
  4. Merge them, taking the union of their lookaheads.
  5. Renumber the transitions and build ACTION / GOTO from the merged states.
  6. Parse with a stack.

An item is stored as (production number, dot position, lookahead).

Grammar:
    S -> C C
    C -> c C | d

Run:
    python lalr_parser.py                  (interactive)
    python lalr_parser.py --demo           (sample test cases)
    python lalr_parser.py --conflict-demo  (LR(1) grammar that is not LALR(1))
"""

import re
import sys

EPS = "eps"
END = "$"

GRAMMAR = [
    ("S", ("C", "C")),
    ("C", ("c", "C")),
    ("C", ("d",)),
]

# Conflict free in CLR(1), but merging creates a reduce-reduce conflict.
CONFLICT_GRAMMAR = [
    ("S", ("a", "A", "d")),
    ("S", ("b", "B", "d")),
    ("S", ("a", "B", "e")),
    ("S", ("b", "A", "e")),
    ("A", ("c",)),
    ("B", ("c",)),
]

DEMO_INPUTS = ["dd", "cdd", "ccdcd", "d", "ccd", "ddd", "", "cxd"]


class Grammar:
    def __init__(self, rules):
        start = rules[0][0]
        self.start = start + "'"
        self.productions = [(self.start, (start,))] + list(rules)
        self.non_terminals = []
        for lhs, _ in self.productions:
            if lhs not in self.non_terminals:
                self.non_terminals.append(lhs)
        self.terminals = []
        for _, rhs in self.productions:
            for symbol in rhs:
                if symbol not in self.non_terminals and symbol not in self.terminals:
                    self.terminals.append(symbol)

    def text(self, number):
        lhs, rhs = self.productions[number]
        return "%s -> %s" % (lhs, " ".join(rhs) if rhs else EPS)


def first_of_sequence(symbols, first):
    result = set()
    for symbol in symbols:
        if symbol not in first:
            result.add(symbol)
            return result
        result |= first[symbol] - {EPS}
        if EPS not in first[symbol]:
            return result
    result.add(EPS)
    return result


def compute_first(grammar):
    first = {n: set() for n in grammar.non_terminals}
    changed = True
    while changed:
        changed = False
        for lhs, rhs in grammar.productions:
            new = first_of_sequence(rhs, first)
            if not new <= first[lhs]:
                first[lhs] |= new
                changed = True
    return first


# ------------------------- step 2: LR(1) item sets -------------------------

def closure(grammar, first, items):
    """[A -> alpha . B beta, a]  adds  [B -> . gamma, b] for b in FIRST(beta a)."""
    result = list(items)
    seen = set(result)
    for number, dot, lookahead in result:
        rhs = grammar.productions[number][1]
        if dot >= len(rhs) or rhs[dot] not in grammar.non_terminals:
            continue
        lookaheads = first_of_sequence(rhs[dot + 1:] + (lookahead,), first)
        for i, (lhs, _) in enumerate(grammar.productions):
            if lhs != rhs[dot]:
                continue
            for b in sorted(lookaheads):
                if (i, 0, b) not in seen:
                    seen.add((i, 0, b))
                    result.append((i, 0, b))
    return result


def goto(grammar, first, items, symbol):
    moved = []
    for number, dot, lookahead in items:
        rhs = grammar.productions[number][1]
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.append((number, dot + 1, lookahead))
    return closure(grammar, first, moved)


def canonical_collection(grammar, first):
    states = [closure(grammar, first, [(0, 0, END)])]
    index = {frozenset(states[0]): 0}
    transitions = {}
    for i, state in enumerate(states):
        symbols = []
        for number, dot, _ in state:
            rhs = grammar.productions[number][1]
            if dot < len(rhs) and rhs[dot] not in symbols:
                symbols.append(rhs[dot])
        for symbol in symbols:
            target = goto(grammar, first, state, symbol)
            key = frozenset(target)
            if key not in index:
                index[key] = len(states)
                states.append(target)
            transitions[(i, symbol)] = index[key]
    return states, transitions


# ------------------------ steps 3 to 5: merging ------------------------

def core_of(state):
    """The LR(0) core: the items without their lookaheads."""
    return frozenset((number, dot) for number, dot, _ in state)


def merge_by_core(states, transitions):
    """
    Returns (merged_states, merged_transitions, groups) where groups[k]
    lists the LR(1) state numbers that became LALR state k.
    """
    group_of_core = {}
    groups = []
    for i, state in enumerate(states):
        core = core_of(state)
        if core not in group_of_core:
            group_of_core[core] = len(groups)
            groups.append([])
        groups[group_of_core[core]].append(i)

    new_number = {old: k for k, group in enumerate(groups) for old in group}

    merged_states = []
    for group in groups:
        items = []
        for old in group:
            for item in states[old]:
                if item not in items:        # union of the lookaheads
                    items.append(item)
        merged_states.append(items)

    # GOTO depends only on the core, so merged transitions never clash.
    merged_transitions = {}
    for (i, symbol), j in transitions.items():
        merged_transitions[(new_number[i], symbol)] = new_number[j]

    return merged_states, merged_transitions, groups


def build_table(grammar, states, transitions):
    action, goto_table = {}, {}

    def add(state, terminal, entry):
        cell = action.setdefault((state, terminal), [])
        if entry not in cell:
            cell.append(entry)

    for (i, symbol), j in transitions.items():
        if symbol in grammar.non_terminals:
            goto_table[(i, symbol)] = j
        else:
            add(i, symbol, "s%d" % j)

    for i, state in enumerate(states):
        for number, dot, lookahead in state:
            if dot != len(grammar.productions[number][1]):
                continue
            if number == 0:
                add(i, END, "acc")
            else:
                add(i, lookahead, "r%d" % number)

    conflicts = []
    for (state, terminal), cell in sorted(action.items()):
        if len(cell) > 1:
            kind = ("shift-reduce" if any(e.startswith("s") for e in cell)
                    else "reduce-reduce")
            conflicts.append((state, terminal, kind, cell))
    return action, goto_table, conflicts


# ------------------------------- printing --------------------------------

def print_states(grammar, states, transitions):
    order = grammar.terminals + [END]
    for i, state in enumerate(states):
        print("\n  I%d:" % i)
        grouped = {}
        for number, dot, lookahead in state:
            grouped.setdefault((number, dot), []).append(lookahead)
        for (number, dot), lookaheads in grouped.items():
            lhs, rhs = grammar.productions[number]
            symbols = list(rhs[:dot]) + ["."] + list(rhs[dot:])
            print("      [ %s -> %s , %s ]" % (
                lhs, " ".join(symbols), " / ".join(sorted(lookaheads, key=order.index))))
        moves = ["%s -> I%d" % (x, j) for (s, x), j in transitions.items() if s == i]
        if moves:
            print("    goto: " + ",  ".join(moves))


def print_table(grammar, count, action, goto_table):
    terminals = grammar.terminals + [END]
    non_terminals = grammar.non_terminals[1:]
    rows = [["State"] + terminals + non_terminals]
    for i in range(count):
        row = [str(i)]
        row += ["/".join(action.get((i, a), [])) for a in terminals]
        row += [str(goto_table.get((i, n), "")) for n in non_terminals]
        rows.append(row)
    widths = [max(len(r[c]) for r in rows) for c in range(len(rows[0]))]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print("\nLALR(1) Parsing Table (ACTION columns, then GOTO columns):")
    print(line)
    for n, row in enumerate(rows):
        print("|" + "|".join(" %-*s " % (w, c) for w, c in zip(widths, row)) + "|")
        if n == 0:
            print(line)
    print(line)
    print("  sN = shift and go to state N, rN = reduce by production N, acc = accept")


# -------------------------------- parsing --------------------------------

def lr_parse(grammar, tokens, action, goto_table):
    """Standard LR driver. Returns (accepted, steps, message)."""
    tokens = tokens + [END]
    states = [0]
    symbols = []
    pos = 0
    steps = []

    while True:
        state, current = states[-1], tokens[pos]
        shown = "0" + "".join(" %s %d" % (x, s) for x, s in zip(symbols, states[1:]))
        snapshot = (shown, " ".join(tokens[pos:]))
        cell = action.get((state, current))

        if not cell:
            expected = [a for a in grammar.terminals + [END] if (state, a) in action]
            steps.append(snapshot + ("error",))
            return False, steps, "unexpected '%s' in state %d; expected: %s" % (
                current, state, " ".join(expected))

        entry = cell[0]
        if entry == "acc":
            steps.append(snapshot + ("accept",))
            return True, steps, ""
        if entry[0] == "s":
            target = int(entry[1:])
            steps.append(snapshot + ("shift %s, go to %d" % (current, target),))
            symbols.append(current)
            states.append(target)
            pos += 1
        else:
            number = int(entry[1:])
            lhs, rhs = grammar.productions[number]
            steps.append(snapshot + ("reduce by %s" % grammar.text(number),))
            for _ in rhs:
                symbols.pop()
                states.pop()
            symbols.append(lhs)
            states.append(goto_table[(states[-1], lhs)])


def tokenize(grammar, text):
    """Terminals are single characters; spaces are ignored."""
    tokens = []
    for char in re.sub(r"\s+", "", text):
        if char not in grammar.terminals:
            raise ValueError("invalid symbol '%s' in input" % char)
        tokens.append(char)
    return tokens


def print_steps(steps):
    w1 = max(len("STACK (state symbol state...)"), max(len(s[0]) for s in steps))
    w2 = max(len("INPUT"), max(len(s[1]) for s in steps))
    print("\n  %-*s  %*s  %s" % (w1, "STACK (state symbol state...)", w2, "INPUT", "ACTION"))
    print("  " + "-" * (w1 + w2 + 26))
    for stack, remaining, act in steps:
        print("  %-*s  %*s  %s" % (w1, stack, w2, remaining, act))


def parse_and_report(grammar, text, action, goto_table):
    print("\nInput: %r" % text)
    try:
        tokens = tokenize(grammar, text)
    except ValueError as problem:
        print("  Lexical error: %s" % problem)
        print("Result: REJECTED")
        return False
    accepted, steps, message = lr_parse(grammar, tokens, action, goto_table)
    print_steps(steps)
    if message:
        print("\n  Syntax error: %s" % message)
    print("Result: %s" % ("ACCEPTED" if accepted else "REJECTED"))
    return accepted


def analyse(rules):
    """Build and print everything. Returns (grammar, action, goto, conflicts)."""
    grammar = Grammar(rules)
    print("Augmented grammar:")
    for number in range(len(grammar.productions)):
        print("  %d. %s" % (number, grammar.text(number)))

    first = compute_first(grammar)
    print()
    for n in grammar.non_terminals:
        print("  FIRST(%s) = { %s }" % (n, ", ".join(sorted(first[n]))))

    states, transitions = canonical_collection(grammar, first)
    print("\nStep A - canonical LR(1) item sets (%d states):" % len(states))
    print_states(grammar, states, transitions)
    clr_conflicts = build_table(grammar, states, transitions)[2]

    merged, merged_transitions, groups = merge_by_core(states, transitions)
    print("\nStep B - merge states that have the same LR(0) core:")
    for k, group in enumerate(groups):
        names = " + ".join("I%d" % i for i in group)
        note = "(merged)" if len(group) > 1 else ""
        print("  LALR state %d = LR(1) %s %s" % (k, names, note))
    print("  States reduced from %d to %d." % (len(states), len(merged)))

    print("\nStep C - LALR(1) item sets (lookaheads combined):")
    print_states(grammar, merged, merged_transitions)

    action, goto_table, conflicts = build_table(grammar, merged, merged_transitions)
    print_table(grammar, len(merged), action, goto_table)

    print("\nConflicts in the canonical LR(1) table: %d" % len(clr_conflicts))
    print("Conflicts in the LALR(1) table        : %d" % len(conflicts))
    if conflicts:
        print("\nCONFLICTS - this grammar is NOT LALR(1):")
        for state, terminal, kind, cell in conflicts:
            print("  state %d on '%s': %s (%s)" % (state, terminal, kind, "/".join(cell)))
    else:
        print("No conflicts: the grammar is LALR(1).")
    return grammar, action, goto_table, conflicts


def main():
    print("=" * 66)
    print("Practical 8: LALR(1) Parsing")
    print("=" * 66)

    if "--conflict-demo" in sys.argv:
        analyse(CONFLICT_GRAMMAR)
        return

    grammar, action, goto_table, conflicts = analyse(GRAMMAR)
    if conflicts:
        print("Cannot parse with a conflicting table.")
        return
    print("Terminals: c d   (example input: cdd)")

    if "--demo" in sys.argv:
        for text in DEMO_INPUTS:
            parse_and_report(grammar, text, action, goto_table)
        return

    while True:
        try:
            text = input("\nEnter input string (or 'exit'): ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        parse_and_report(grammar, text, action, goto_table)


if __name__ == "__main__":
    main()
