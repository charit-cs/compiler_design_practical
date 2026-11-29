"""
Practical 2: Predictive Parser (table-driven LL(1))

Steps:
  1. Compute FIRST sets.
  2. Compute FOLLOW sets.
  3. Build the LL(1) table and detect conflicts.
  4. Parse the input using an explicit stack.

Run:
    python predictive_parser.py                  (interactive)
    python predictive_parser.py --demo           (sample test cases)
    python predictive_parser.py --conflict-demo  (a grammar that is NOT LL(1))
"""

import re
import sys

EPS = "eps"   # the empty string
END = "$"     # end-of-input marker

# Each non-terminal maps to a list of right-hand sides. [] means eps.
GRAMMAR = {
    "E":  [["T", "E'"]],
    "E'": [["+", "T", "E'"], []],
    "T":  [["F", "T'"]],
    "T'": [["*", "F", "T'"], []],
    "F":  [["(", "E", ")"], ["id"]],
}
START = "E"

# Dangling-else grammar: ambiguous, therefore not LL(1).
CONFLICT_GRAMMAR = {
    "S":  [["i", "c", "t", "S", "S'"], ["a"]],
    "S'": [["e", "S"], []],
}

DEMO_INPUTS = ["id+id*id", "(a+b)*c", "x", "id+", "(id", "id id", "", "a-b"]


def get_terminals(grammar):
    """Every symbol that never appears on a left-hand side is a terminal."""
    terminals = []
    for productions in grammar.values():
        for rhs in productions:
            for symbol in rhs:
                if symbol not in grammar and symbol not in terminals:
                    terminals.append(symbol)
    return terminals


def first_of_sequence(symbols, first):
    """FIRST of a string of grammar symbols X1 X2 ... Xn."""
    result = set()
    for symbol in symbols:
        if symbol not in first:           # terminal
            result.add(symbol)
            return result
        result |= first[symbol] - {EPS}
        if EPS not in first[symbol]:      # this symbol cannot vanish
            return result
    result.add(EPS)                       # every symbol can vanish
    return result


def compute_first(grammar):
    """Repeat until no FIRST set grows any more."""
    first = {non_terminal: set() for non_terminal in grammar}
    changed = True
    while changed:
        changed = False
        for lhs, productions in grammar.items():
            for rhs in productions:
                new = first_of_sequence(rhs, first)
                if not new <= first[lhs]:
                    first[lhs] |= new
                    changed = True
    return first


def compute_follow(grammar, first, start):
    """
    Rules:
      1. $ is in FOLLOW(start).
      2. For A -> alpha B beta, add FIRST(beta) - eps to FOLLOW(B).
      3. If beta can derive eps, add FOLLOW(A) to FOLLOW(B).
    """
    follow = {non_terminal: set() for non_terminal in grammar}
    follow[start].add(END)
    changed = True
    while changed:
        changed = False
        for lhs, productions in grammar.items():
            for rhs in productions:
                for i, symbol in enumerate(rhs):
                    if symbol not in grammar:
                        continue
                    rest = first_of_sequence(rhs[i + 1:], first)
                    new = rest - {EPS}
                    if EPS in rest:
                        new |= follow[lhs]
                    if not new <= follow[symbol]:
                        follow[symbol] |= new
                        changed = True
    return follow


def build_table(grammar, first, follow):
    """
    For each production A -> alpha:
      - for each terminal a in FIRST(alpha), put it in M[A, a]
      - if eps is in FIRST(alpha), for each b in FOLLOW(A), put it in M[A, b]
    A cell with two different productions is a conflict.
    """
    table = {}
    conflicts = []
    for lhs, productions in grammar.items():
        for rhs in productions:
            lookaheads = first_of_sequence(rhs, first)
            if EPS in lookaheads:
                lookaheads = (lookaheads - {EPS}) | follow[lhs]
            for terminal in sorted(lookaheads):
                key = (lhs, terminal)
                if key in table and table[key] != rhs:
                    conflicts.append((lhs, terminal, table[key], rhs))
                else:
                    table[key] = rhs
    return table, conflicts


def rule_text(lhs, rhs):
    return "%s -> %s" % (lhs, " ".join(rhs) if rhs else EPS)


def print_sets(title, sets):
    print("\n%s sets:" % title)
    for non_terminal, values in sets.items():
        print("  %s(%s) = { %s }" % (title, non_terminal, ", ".join(sorted(values))))


def print_table(grammar, table):
    columns = get_terminals(grammar) + [END]
    rows = [[""] + columns]
    for non_terminal in grammar:
        row = [non_terminal]
        for terminal in columns:
            key = (non_terminal, terminal)
            row.append(rule_text(non_terminal, table[key]) if key in table else "")
        rows.append(row)
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print("\nLL(1) Parsing Table (blank = error):")
    print(line)
    for row in rows:
        print("|" + "|".join(" %-*s " % (w, cell) for w, cell in zip(widths, row)) + "|")
        print(line)


def tokenize(text):
    """Names and whole numbers become 'id'."""
    tokens = []
    for word in re.findall(r"\w+|\S", text, re.ASCII):
        if re.fullmatch(r"[A-Za-z_]\w*|\d+", word, re.ASCII):
            tokens.append("id")
        elif word in get_terminals(GRAMMAR):
            tokens.append(word)
        else:
            raise ValueError("invalid symbol '%s' in input" % word)
    return tokens


def ll1_parse(tokens, grammar, table, start):
    """Stack-based predictive parsing. Returns (accepted, steps, message)."""
    tokens = tokens + [END]
    stack = [END, start]           # top of stack is the end of the list
    pos = 0
    steps = []

    while True:
        top = stack[-1]
        current = tokens[pos]
        snapshot = (" ".join(stack), " ".join(tokens[pos:]))

        if top == END and current == END:
            steps.append(snapshot + ("Accept",))
            return True, steps, ""

        if top in grammar:                                   # non-terminal
            if (top, current) not in table:
                expected = sorted(a for (n, a) in table if n == top)
                message = "no entry M[%s, %s]; expected one of: %s" % (
                    top, current, " ".join(expected))
                steps.append(snapshot + ("Error",))
                return False, steps, message
            rhs = table[(top, current)]
            steps.append(snapshot + ("Expand " + rule_text(top, rhs),))
            stack.pop()
            stack.extend(reversed(rhs))   # leftmost symbol ends up on top
        elif top == current:                                 # terminal match
            steps.append(snapshot + ("Match " + current,))
            stack.pop()
            pos += 1
        else:
            steps.append(snapshot + ("Error",))
            return False, steps, "expected '%s' but found '%s'" % (top, current)


def print_steps(steps):
    w1 = max(len("STACK (top at right)"), max(len(s[0]) for s in steps))
    w2 = max(len("INPUT"), max(len(s[1]) for s in steps))
    print("\n  %-*s  %*s  %s" % (w1, "STACK (top at right)", w2, "INPUT", "ACTION"))
    print("  " + "-" * (w1 + w2 + 24))
    for stack, remaining, action in steps:
        print("  %-*s  %*s  %s" % (w1, stack, w2, remaining, action))


def parse_and_report(text, table):
    print("\nInput: %r" % text)
    try:
        tokens = tokenize(text)
    except ValueError as problem:
        print("  Lexical error: %s" % problem)
        print("Result: REJECTED")
        return False
    accepted, steps, message = ll1_parse(tokens, GRAMMAR, table, START)
    print_steps(steps)
    if message:
        print("\n  Syntax error: %s" % message)
    print("Result: %s" % ("ACCEPTED" if accepted else "REJECTED"))
    return accepted


def show_grammar(grammar):
    for lhs, productions in grammar.items():
        print("  %-2s -> %s" % (lhs, " | ".join(" ".join(r) if r else EPS
                                                for r in productions)))


def analyse(grammar, start):
    """Print grammar, FIRST, FOLLOW, table and conflicts."""
    print("Grammar:")
    show_grammar(grammar)
    first = compute_first(grammar)
    follow = compute_follow(grammar, first, start)
    table, conflicts = build_table(grammar, first, follow)
    print_sets("FIRST", first)
    print_sets("FOLLOW", follow)
    print_table(grammar, table)
    if conflicts:
        print("\nCONFLICTS found - this grammar is NOT LL(1):")
        for lhs, terminal, old, new in conflicts:
            print("  M[%s, %s]:  %s   and   %s" % (
                lhs, terminal, rule_text(lhs, old), rule_text(lhs, new)))
    else:
        print("\nNo conflicts: the grammar is LL(1).")
    return table, conflicts


def main():
    print("=" * 66)
    print("Practical 2: Predictive Parsing (LL(1))")
    print("=" * 66)

    if "--conflict-demo" in sys.argv:
        print("(i = if, c = condition, t = then, e = else, a = other statement)")
        analyse(CONFLICT_GRAMMAR, "S")
        return

    table, conflicts = analyse(GRAMMAR, START)
    if conflicts:
        print("Cannot parse with a conflicting table.")
        return
    print("Any name or whole number counts as 'id' (example: a+b*10).")

    if "--demo" in sys.argv:
        for text in DEMO_INPUTS:
            parse_and_report(text, table)
        return

    while True:
        try:
            text = input("\nEnter input string (or 'exit'): ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        parse_and_report(text, table)


if __name__ == "__main__":
    main()
