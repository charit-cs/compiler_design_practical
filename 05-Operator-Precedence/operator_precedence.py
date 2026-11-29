"""
Practical 5: Operator Precedence Parser

Grammar (an operator grammar: no eps, no two adjacent non-terminals):
    E -> E + T | E - T | T
    T -> T * F | T / F | F
    F -> P ^ F | P
    P -> ( E ) | id

Steps:
  1. Check that the grammar is an operator grammar.
  2. Compute FIRSTVT and LASTVT.
  3. Build the precedence relations  <  =  >  and detect conflicts.
  4. Parse with shift / reduce decisions taken from the table.

Run:
    python operator_precedence.py                  (interactive)
    python operator_precedence.py --demo           (sample test cases)
    python operator_precedence.py --conflict-demo  (ambiguous grammar)
"""

import re
import sys

END = "$"
NT = "N"    # placeholder for any non-terminal on the parsing stack

GRAMMAR = {
    "E": [["E", "+", "T"], ["E", "-", "T"], ["T"]],
    "T": [["T", "*", "F"], ["T", "/", "F"], ["F"]],
    "F": [["P", "^", "F"], ["P"]],
    "P": [["(", "E", ")"], ["id"]],
}
START = "E"

# Ambiguous grammar: gives conflicting relations.
CONFLICT_GRAMMAR = {"E": [["E", "+", "E"], ["E", "*", "E"], ["id"]]}

DEMO_INPUTS = ["id+id*id", "(a+b)*c-d/e", "a^b^c", "id+*id", "(id+id",
               "id id", "()", "", "a%b"]


def get_terminals(grammar):
    terminals = []
    for productions in grammar.values():
        for rhs in productions:
            for symbol in rhs:
                if symbol not in grammar and symbol not in terminals:
                    terminals.append(symbol)
    return terminals


def check_operator_grammar(grammar):
    """Return a list of rule violations (empty list = operator grammar)."""
    errors = []
    for lhs, productions in grammar.items():
        for rhs in productions:
            if not rhs:
                errors.append("%s -> eps is not allowed" % lhs)
            for left, right in zip(rhs, rhs[1:]):
                if left in grammar and right in grammar:
                    errors.append("%s -> %s has adjacent non-terminals"
                                  % (lhs, " ".join(rhs)))
    return errors


def compute_vt(grammar, from_left=True):
    """
    from_left=True  gives FIRSTVT: the first terminal a non-terminal can produce
    from_left=False gives LASTVT : the last  terminal a non-terminal can produce

    FIRSTVT rules:  A -> a...   or A -> B a...  : a is in FIRSTVT(A)
                    A -> B...                   : add FIRSTVT(B) to FIRSTVT(A)
    LASTVT is the mirror image (read the right-hand side backwards).
    """
    vt = {n: set() for n in grammar}
    changed = True
    while changed:
        changed = False
        for lhs, productions in grammar.items():
            for rhs in productions:
                symbols = rhs if from_left else rhs[::-1]
                new = set()
                if symbols[0] in grammar:
                    new |= vt[symbols[0]]
                    if len(symbols) > 1 and symbols[1] not in grammar:
                        new.add(symbols[1])
                else:
                    new.add(symbols[0])
                if not new <= vt[lhs]:
                    vt[lhs] |= new
                    changed = True
    return vt


def build_relations(grammar, start, firstvt, lastvt):
    """
    For every right-hand side:
        a b    or  a B b   :  a = b
        a B                :  a < every terminal of FIRSTVT(B)
        B b                :  every terminal of LASTVT(B) > b
    and  $ < FIRSTVT(start),  LASTVT(start) > $
    relations[(a, b)] is a set so that conflicts can be detected.
    """
    relations = {}

    def add(a, relation, b):
        relations.setdefault((a, b), set()).add(relation)

    for productions in grammar.values():
        for rhs in productions:
            for i in range(len(rhs) - 1):
                x, y = rhs[i], rhs[i + 1]
                if x not in grammar and y not in grammar:
                    add(x, "=", y)
                if (i + 2 < len(rhs) and x not in grammar and y in grammar
                        and rhs[i + 2] not in grammar):
                    add(x, "=", rhs[i + 2])
                if x not in grammar and y in grammar:
                    for b in firstvt[y]:
                        add(x, "<", b)
                if x in grammar and y not in grammar:
                    for a in lastvt[x]:
                        add(a, ">", y)

    for b in firstvt[start]:
        add(END, "<", b)
    for a in lastvt[start]:
        add(a, ">", END)
    return relations


def find_conflicts(relations):
    return [(a, b, sorted(rels)) for (a, b), rels in relations.items() if len(rels) > 1]


def print_relations(grammar, relations):
    symbols = get_terminals(grammar) + [END]
    print("\nOperator Precedence Table (row = stack top terminal, column = input):")
    line = "+-----" * (len(symbols) + 1) + "+"
    print(line)
    print("|     |" + "|".join(" %-3s " % s for s in symbols) + "|")
    print(line)
    for a in symbols:
        cells = []
        for b in symbols:
            cells.append("".join(sorted(relations.get((a, b), set()))))
        print("| %-3s |" % a + "|".join(" %-3s " % c for c in cells) + "|")
        print(line)
    print("  <  yields precedence     =  equal precedence")
    print("  >  takes precedence      blank = error")


def top_terminal_index(stack, below):
    """Index of the first terminal found going down from position 'below'."""
    i = below - 1
    while stack[i] == NT:
        i -= 1
    return i


def precedence_parse(tokens, grammar, relations):
    """Returns (accepted, steps, message). The table must be conflict free."""
    # A handle must have the same shape as some right-hand side, where all
    # non-terminals look alike. Example: "N + N" matches  E -> E + T.
    shapes = {}
    for lhs, productions in grammar.items():
        for rhs in productions:
            shape = tuple(NT if s in grammar else s for s in rhs)
            if shape != (NT,):          # unit productions are skipped
                shapes[shape] = "%s -> %s" % (lhs, " ".join(rhs))

    tokens = tokens + [END]
    stack = [END]
    pos = 0
    steps = []

    while True:
        current = tokens[pos]
        snapshot = (" ".join(stack), " ".join(tokens[pos:]))

        if current == END and stack == [END, NT]:
            steps.append(snapshot + ("", "ACCEPT"))
            return True, steps, ""

        a = stack[top_terminal_index(stack, len(stack))]
        relation = next(iter(relations.get((a, current), [])), None)

        if relation is None:
            steps.append(snapshot + ("", "ERROR"))
            return False, steps, "no precedence relation between '%s' and '%s'" % (a, current)

        if relation in ("<", "="):
            steps.append(snapshot + ("%s %s %s" % (a, relation, current), "SHIFT " + current))
            stack.append(current)
            pos += 1
            continue

        # relation is ">": pop back to the terminal that has "<" with the next one
        right = top_terminal_index(stack, len(stack))
        while True:
            left = top_terminal_index(stack, right)
            if "<" in relations.get((stack[left], stack[right]), set()):
                break
            right = left
        handle = tuple(stack[left + 1:])
        why = "%s > %s" % (a, current)

        if handle not in shapes:
            steps.append(snapshot + (why, "ERROR"))
            return False, steps, "'%s' is not a valid handle" % " ".join(handle)

        steps.append(snapshot + (why, "REDUCE %s  (%s)" % (" ".join(handle), shapes[handle])))
        del stack[left + 1:]
        stack.append(NT)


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


def print_steps(steps):
    headers = ("STACK (top at right)", "INPUT", "RELATION")
    w = [max(len(headers[i]), max(len(s[i]) for s in steps)) for i in range(3)]
    print("\n  %-*s  %*s  %-*s  %s" % (w[0], headers[0], w[1], headers[1],
                                      w[2], headers[2], "OPERATION"))
    print("  " + "-" * (sum(w) + 36))
    for stack, remaining, relation, action in steps:
        print("  %-*s  %*s  %-*s  %s" % (w[0], stack, w[1], remaining,
                                         w[2], relation, action))


def parse_and_report(text, relations):
    print("\nInput: %r" % text)
    try:
        tokens = tokenize(text)
    except ValueError as problem:
        print("  Lexical error: %s" % problem)
        print("Result: REJECTED")
        return False
    accepted, steps, message = precedence_parse(tokens, GRAMMAR, relations)
    print_steps(steps)
    if message:
        print("\n  Syntax error: %s" % message)
    print("Result: %s" % ("ACCEPTED" if accepted else "REJECTED"))
    return accepted


def analyse(grammar, start):
    """Print everything derived from the grammar. Returns (relations, usable)."""
    print("Grammar:")
    for lhs, productions in grammar.items():
        print("  %s -> %s" % (lhs, " | ".join(" ".join(r) for r in productions)))

    errors = check_operator_grammar(grammar)
    if errors:
        print("\nNot an operator grammar:")
        for error in errors:
            print("  " + error)
        return {}, False

    firstvt = compute_vt(grammar, from_left=True)
    lastvt = compute_vt(grammar, from_left=False)
    print()
    for n in grammar:
        print("  FIRSTVT(%s) = { %s }" % (n, ", ".join(sorted(firstvt[n]))))
    for n in grammar:
        print("  LASTVT(%s)  = { %s }" % (n, ", ".join(sorted(lastvt[n]))))

    relations = build_relations(grammar, start, firstvt, lastvt)
    print_relations(grammar, relations)

    conflicts = find_conflicts(relations)
    if conflicts:
        print("\nCONFLICTS - this is NOT an operator precedence grammar:")
        for a, b, rels in conflicts:
            print("  between '%s' and '%s': %s" % (a, b, " and ".join(rels)))
        return relations, False
    print("\nNo precedence conflicts.")
    return relations, True


def main():
    print("=" * 66)
    print("Practical 5: Operator Precedence Parsing")
    print("=" * 66)

    if "--conflict-demo" in sys.argv:
        analyse(CONFLICT_GRAMMAR, "E")
        return

    relations, usable = analyse(GRAMMAR, START)
    if not usable:
        return
    print("Any name or whole number counts as 'id'. Unary minus is not supported.")

    if "--demo" in sys.argv:
        for text in DEMO_INPUTS:
            parse_and_report(text, relations)
        return

    while True:
        try:
            text = input("\nEnter input string (or 'exit'): ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        parse_and_report(text, relations)


if __name__ == "__main__":
    main()
