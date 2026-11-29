"""
Practical 4: Shift-Reduce Parser

Bottom-up parsing with two operations:
    SHIFT  - push the next input symbol on the stack
    REDUCE - replace a handle on top of the stack by its left-hand side

Grammar:
    E -> E + T | T
    T -> T * F | F
    F -> ( E ) | id

How a handle is recognised (for a production A -> beta):
    1. beta is on top of the stack,
    2. the next input symbol can follow A          (FOLLOW set), and
    3. the stack symbol below beta can precede A   (PRECEDE set).
If more than one production passes, the longest right-hand side is used.
If none passes, the parser shifts. FOLLOW and PRECEDE are computed from
the grammar, so nothing about particular input strings is hardcoded.

Run:
    python shift_reduce.py          (interactive)
    python shift_reduce.py --demo   (sample test cases)
"""

import re
import sys

END = "$"

PRODUCTIONS = [
    ("E", ["E", "+", "T"]),
    ("E", ["T"]),
    ("T", ["T", "*", "F"]),
    ("T", ["F"]),
    ("F", ["(", "E", ")"]),
    ("F", ["id"]),
]
START = "E"
NON_TERMINALS = ["E", "T", "F"]
TERMINALS = ["+", "*", "(", ")", "id"]

DEMO_INPUTS = ["id+id*id", "(a+b)*c", "((x))", "id+*id", "(id", "id)", "", "a-b"]


def compute_first():
    """FIRST sets. The grammar has no eps productions, so only rhs[0] matters."""
    first = {n: set() for n in NON_TERMINALS}
    changed = True
    while changed:
        changed = False
        for lhs, rhs in PRODUCTIONS:
            head = rhs[0]
            new = first[head] if head in first else {head}
            if not new <= first[lhs]:
                first[lhs] |= new
                changed = True
    return first


def compute_follow(first):
    """Terminals that may appear just after each non-terminal."""
    follow = {n: set() for n in NON_TERMINALS}
    follow[START].add(END)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in PRODUCTIONS:
            for i, symbol in enumerate(rhs):
                if symbol not in follow:
                    continue
                if i + 1 < len(rhs):
                    after = rhs[i + 1]
                    new = first[after] if after in first else {after}
                else:
                    new = follow[lhs]
                if not new <= follow[symbol]:
                    follow[symbol] |= new
                    changed = True
    return follow


def compute_precede():
    """Stack symbols that may appear just below each non-terminal."""
    precede = {n: set() for n in NON_TERMINALS}
    precede[START].add(END)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in PRODUCTIONS:
            for i, symbol in enumerate(rhs):
                if symbol not in precede:
                    continue
                # Inside the rhs it is the symbol on the left;
                # at the start it is whatever can precede the lhs.
                new = {rhs[i - 1]} if i > 0 else precede[lhs]
                if not new <= precede[symbol]:
                    precede[symbol] |= new
                    changed = True
    return precede


def find_handle(stack, lookahead, follow, precede):
    """Return the production (lhs, rhs) to reduce by, or None."""
    best = None
    for lhs, rhs in PRODUCTIONS:
        n = len(rhs)
        if len(stack) <= n or stack[-n:] != rhs:
            continue                              # rhs is not on top
        below = stack[-n - 1]
        if lookahead not in follow[lhs] or below not in precede[lhs]:
            continue                              # it is not a handle here
        if best is None or n > len(best[1]):
            best = (lhs, rhs)
    return best


def shift_reduce_parse(tokens, follow, precede):
    """Returns (accepted, steps, message)."""
    tokens = tokens + [END]
    stack = [END]
    pos = 0
    steps = []

    while True:
        current = tokens[pos]
        snapshot = (" ".join(stack), " ".join(tokens[pos:]))

        if stack == [END, START] and current == END:
            steps.append(snapshot + ("ACCEPT",))
            return True, steps, ""

        handle = find_handle(stack, current, follow, precede)
        if handle:
            lhs, rhs = handle
            steps.append(snapshot + ("REDUCE %s -> %s" % (lhs, " ".join(rhs)),))
            del stack[-len(rhs):]
            stack.append(lhs)
        elif current != END:
            steps.append(snapshot + ("SHIFT %s" % current,))
            stack.append(current)
            pos += 1
        else:
            steps.append(snapshot + ("ERROR",))
            return False, steps, "no handle to reduce and no input left to shift"


def tokenize(text):
    """Names and whole numbers become 'id'."""
    tokens = []
    for word in re.findall(r"\w+|\S", text, re.ASCII):
        if re.fullmatch(r"[A-Za-z_]\w*|\d+", word, re.ASCII):
            tokens.append("id")
        elif word in TERMINALS:
            tokens.append(word)
        else:
            raise ValueError("invalid symbol '%s' in input" % word)
    return tokens


def print_steps(steps):
    w1 = max(len("STACK (top at right)"), max(len(s[0]) for s in steps))
    w2 = max(len("INPUT"), max(len(s[1]) for s in steps))
    print("\n  %-*s  %*s  %s" % (w1, "STACK (top at right)", w2, "INPUT", "OPERATION"))
    print("  " + "-" * (w1 + w2 + 24))
    for stack, remaining, action in steps:
        print("  %-*s  %*s  %s" % (w1, stack, w2, remaining, action))


def parse_and_report(text, follow, precede):
    print("\nInput: %r" % text)
    try:
        tokens = tokenize(text)
    except ValueError as problem:
        print("  Lexical error: %s" % problem)
        print("Result: REJECTED")
        return False
    accepted, steps, message = shift_reduce_parse(tokens, follow, precede)
    print_steps(steps)
    if message:
        print("\n  Syntax error: %s" % message)
    print("Result: %s" % ("ACCEPTED" if accepted else "REJECTED"))
    return accepted


def main():
    print("=" * 66)
    print("Practical 4: Shift-Reduce Parsing")
    print("=" * 66)
    print("Grammar:")
    for number, (lhs, rhs) in enumerate(PRODUCTIONS, start=1):
        print("  %d. %s -> %s" % (number, lhs, " ".join(rhs)))

    follow = compute_follow(compute_first())
    precede = compute_precede()
    print("\nSets used to recognise handles:")
    for n in NON_TERMINALS:
        print("  FOLLOW(%s)  = { %s }" % (n, ", ".join(sorted(follow[n]))))
        print("  PRECEDE(%s) = { %s }" % (n, ", ".join(sorted(precede[n]))))
    print("\nAny name or whole number counts as 'id' (example: a+b*10).")

    if "--demo" in sys.argv:
        for text in DEMO_INPUTS:
            parse_and_report(text, follow, precede)
        return

    while True:
        try:
            text = input("\nEnter input string (or 'exit'): ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        parse_and_report(text, follow, precede)


if __name__ == "__main__":
    main()
