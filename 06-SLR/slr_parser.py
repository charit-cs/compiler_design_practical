"""
Practical 6: SLR(1) Parser

Steps:
  1. Augment the grammar with S' -> S.
  2. Compute FIRST and FOLLOW.
  3. Build the canonical collection of LR(0) item sets (CLOSURE and GOTO).
  4. Build ACTION and GOTO tables. A reduction by A -> alpha is entered
     only under the terminals in FOLLOW(A).
  5. Parse with a stack.

An LR(0) item is stored as (production number, dot position).

Run:
    python slr_parser.py                  (interactive)
    python slr_parser.py --demo           (sample test cases)
    python slr_parser.py --conflict-demo  (a grammar that is NOT SLR(1))
"""

import re
import sys

EPS = "eps"
END = "$"

GRAMMAR = [
    ("E", ("E", "+", "T")),
    ("E", ("T",)),
    ("T", ("T", "*", "F")),
    ("T", ("F",)),
    ("F", ("(", "E", ")")),
    ("F", ("id",)),
]

# Unambiguous, but FOLLOW sets are too coarse for it.
CONFLICT_GRAMMAR = [
    ("S", ("L", "=", "R")),
    ("S", ("R",)),
    ("L", ("*", "R")),
    ("L", ("id",)),
    ("R", ("L",)),
]

DEMO_INPUTS = ["id+id*id", "(a+b)*c", "x", "id+*id", "(id", "id)", "", "a-b"]


class Grammar:
    def __init__(self, rules):
        start = rules[0][0]
        self.start = start + "'"
        # Production 0 is the augmented production S' -> S.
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


# ---------------------------- FIRST and FOLLOW ----------------------------

def first_of_sequence(symbols, first):
    result = set()
    for symbol in symbols:
        if symbol not in first:               # terminal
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


def compute_follow(grammar, first):
    follow = {n: set() for n in grammar.non_terminals}
    follow[grammar.start].add(END)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in grammar.productions:
            for i, symbol in enumerate(rhs):
                if symbol not in follow:
                    continue
                rest = first_of_sequence(rhs[i + 1:], first)
                new = rest - {EPS}
                if EPS in rest:
                    new |= follow[lhs]
                if not new <= follow[symbol]:
                    follow[symbol] |= new
                    changed = True
    return follow


# ---------------------------- LR(0) item sets ----------------------------

def closure(grammar, items):
    """If A -> alpha . B beta is in the set, add every B -> . gamma."""
    result = list(items)
    for number, dot in result:                # the list grows while we scan it
        rhs = grammar.productions[number][1]
        if dot < len(rhs) and rhs[dot] in grammar.non_terminals:
            for i, (lhs, _) in enumerate(grammar.productions):
                if lhs == rhs[dot] and (i, 0) not in result:
                    result.append((i, 0))
    return result


def goto(grammar, items, symbol):
    """Move the dot over 'symbol', then take the closure."""
    moved = []
    for number, dot in items:
        rhs = grammar.productions[number][1]
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.append((number, dot + 1))
    return closure(grammar, moved)


def canonical_collection(grammar):
    """Returns (states, transitions) where transitions[(i, X)] = j."""
    states = [closure(grammar, [(0, 0)])]
    index = {frozenset(states[0]): 0}         # item set -> state number
    transitions = {}
    for i, state in enumerate(states):        # 'states' grows while we scan it
        symbols = []
        for number, dot in state:
            rhs = grammar.productions[number][1]
            if dot < len(rhs) and rhs[dot] not in symbols:
                symbols.append(rhs[dot])
        for symbol in symbols:
            target = goto(grammar, state, symbol)
            key = frozenset(target)
            if key not in index:
                index[key] = len(states)
                states.append(target)
            transitions[(i, symbol)] = index[key]
    return states, transitions


# ------------------------------ SLR(1) table ------------------------------

def build_table(grammar, states, transitions, follow):
    """
    ACTION[i, a] holds 'sj' (shift), 'rk' (reduce by production k) or 'acc'.
    Each cell is a list so that conflicts are kept and reported.
    """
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
        for number, dot in state:
            lhs, rhs = grammar.productions[number]
            if dot != len(rhs):
                continue                      # dot is not at the end
            if number == 0:
                add(i, END, "acc")
            else:
                for terminal in sorted(follow[lhs]):     # the SLR rule
                    add(i, terminal, "r%d" % number)

    conflicts = []
    for (state, terminal), cell in sorted(action.items()):
        if len(cell) > 1:
            kind = ("shift-reduce" if any(e.startswith("s") for e in cell)
                    else "reduce-reduce")
            conflicts.append((state, terminal, kind, cell))
    return action, goto_table, conflicts


# ------------------------------- printing --------------------------------

def item_text(grammar, item):
    number, dot = item
    lhs, rhs = grammar.productions[number]
    symbols = list(rhs[:dot]) + ["."] + list(rhs[dot:])
    return "%s -> %s" % (lhs, " ".join(symbols))


def print_states(grammar, states, transitions):
    print("\nCanonical collection of LR(0) items (%d states):" % len(states))
    for i, state in enumerate(states):
        print("\n  I%d:" % i)
        for item in state:
            print("      " + item_text(grammar, item))
        moves = ["%s -> I%d" % (x, j) for (s, x), j in transitions.items() if s == i]
        if moves:
            print("    goto: " + ",  ".join(moves))


def print_table(grammar, count, action, goto_table):
    terminals = grammar.terminals + [END]
    non_terminals = grammar.non_terminals[1:]          # leave out S'
    rows = [["State"] + terminals + non_terminals]
    for i in range(count):
        row = [str(i)]
        row += ["/".join(action.get((i, a), [])) for a in terminals]
        row += [str(goto_table.get((i, n), "")) for n in non_terminals]
        rows.append(row)
    widths = [max(len(r[c]) for r in rows) for c in range(len(rows[0]))]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print("\nSLR(1) Parsing Table (ACTION columns, then GOTO columns):")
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
            for _ in rhs:                     # pop one entry per rhs symbol
                symbols.pop()
                states.pop()
            symbols.append(lhs)
            states.append(goto_table[(states[-1], lhs)])


def tokenize(grammar, text):
    """Names and whole numbers become 'id'."""
    tokens = []
    for word in re.findall(r"\w+|\S", text, re.ASCII):
        if re.fullmatch(r"[A-Za-z_]\w*|\d+", word, re.ASCII):
            tokens.append("id")
        elif word in grammar.terminals:
            tokens.append(word)
        else:
            raise ValueError("invalid symbol '%s' in input" % word)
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
    follow = compute_follow(grammar, first)
    print()
    for n in grammar.non_terminals:
        print("  FIRST(%s)  = { %s }" % (n, ", ".join(sorted(first[n]))))
    for n in grammar.non_terminals:
        print("  FOLLOW(%s) = { %s }" % (n, ", ".join(sorted(follow[n]))))

    states, transitions = canonical_collection(grammar)
    print_states(grammar, states, transitions)
    action, goto_table, conflicts = build_table(grammar, states, transitions, follow)
    print_table(grammar, len(states), action, goto_table)

    if conflicts:
        print("\nCONFLICTS - this grammar is NOT SLR(1):")
        for state, terminal, kind, cell in conflicts:
            print("  state %d on '%s': %s (%s)" % (state, terminal, kind, "/".join(cell)))
    else:
        print("\nNo conflicts: the grammar is SLR(1).")
    return grammar, action, goto_table, conflicts


def main():
    print("=" * 66)
    print("Practical 6: SLR(1) Parsing")
    print("=" * 66)

    if "--conflict-demo" in sys.argv:
        analyse(CONFLICT_GRAMMAR)
        return

    grammar, action, goto_table, conflicts = analyse(GRAMMAR)
    if conflicts:
        print("Cannot parse with a conflicting table.")
        return
    print("Any name or whole number counts as 'id' (example: a+b*10).")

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
