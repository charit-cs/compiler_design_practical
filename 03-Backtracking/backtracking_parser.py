"""
Practical 3: Backtracking Parser

A top-down parser that tries the alternatives of a non-terminal one by one.
If a choice leads to failure - even much later in the input - the parser
returns to the old input position and tries the next alternative.

Grammar:
    S -> c A d | c A e
    A -> a | a b

Idea used: keep a list of 'goals' (symbols still to be matched).
  - If the first goal is a terminal, it must equal the current input symbol.
  - If it is a non-terminal, replace it with one of its right-hand sides.
Because the remaining goals travel along with every choice, a failure
anywhere later brings control back to the most recent choice.

Run:
    python backtracking_parser.py          (interactive)
    python backtracking_parser.py --demo   (sample test cases)
"""

import sys

GRAMMAR = {
    "S": [["c", "A", "d"], ["c", "A", "e"]],
    "A": [["a"], ["a", "b"]],
}
START = "S"
TERMINALS = {"a", "b", "c", "d", "e"}

DEMO_INPUTS = ["cad", "cabd", "cae", "cabe", "cab", "cabbd", "cadd", "", "cxd"]


def tokenize(text):
    """Every non-space character is one token."""
    tokens = []
    for char in text:
        if char.isspace():
            continue
        if char not in TERMINALS:
            raise ValueError("invalid symbol '%s' in input" % char)
        tokens.append(char)
    return tokens


class BacktrackingParser:
    def __init__(self, grammar, tokens):
        self.grammar = grammar
        self.tokens = tokens
        self.derivation = []    # productions on the current successful path
        self.backtracks = 0     # how many choices had to be undone

    def log(self, depth, message):
        print("  " + "  " * depth + message)

    def match(self, goals, pos, depth):
        """Can the symbols in 'goals' produce exactly tokens[pos:] ?"""
        if not goals:
            if pos == len(self.tokens):
                return True
            self.log(depth, "FAIL: no goals left but input '%s' remains"
                     % "".join(self.tokens[pos:]))
            return False

        symbol, rest = goals[0], goals[1:]

        if symbol not in self.grammar:                       # terminal
            found = self.tokens[pos] if pos < len(self.tokens) else "end of input"
            if pos < len(self.tokens) and self.tokens[pos] == symbol:
                self.log(depth, "match '%s' at position %d" % (symbol, pos))
                return self.match(rest, pos + 1, depth)
            self.log(depth, "FAIL: expected '%s', found '%s' at position %d"
                     % (symbol, found, pos))
            return False

        # Non-terminal: select productions one at a time.
        alternatives = self.grammar[symbol]
        for number, rhs in enumerate(alternatives, start=1):
            rule = "%s -> %s" % (symbol, " ".join(rhs))
            self.log(depth, "try %s (alternative %d of %d) at position %d"
                     % (rule, number, len(alternatives), pos))
            self.derivation.append(rule)

            # 'pos' itself is never changed here, so the old input position
            # is automatically restored when this call returns False.
            if self.match(rhs + rest, pos, depth + 1):
                return True

            self.derivation.pop()        # undo the choice
            self.backtracks += 1
            self.log(depth, "BACKTRACK: undo %s, restore position %d" % (rule, pos))

        self.log(depth, "no alternative of %s works at position %d" % (symbol, pos))
        return False

    def parse(self, start):
        return self.match([start], 0, 0)


def parse_and_report(text):
    print("\nInput: %r" % text)
    try:
        parser = BacktrackingParser(GRAMMAR, tokenize(text))
        accepted = parser.parse(START)
    except ValueError as problem:
        print("  Lexical error: %s" % problem)
        print("Result: REJECTED")
        return False
    except RecursionError:
        print("  Error: input is too long for this parser")
        print("Result: REJECTED")
        return False

    print("\n  Number of backtracks: %d" % parser.backtracks)
    if accepted:
        print("  Productions used (leftmost derivation):")
        for rule in parser.derivation:
            print("    " + rule)
        print("Result: ACCEPTED")
    else:
        print("Result: REJECTED")
    return accepted


def main():
    print("=" * 66)
    print("Practical 3: Backtracking Parser")
    print("=" * 66)
    print("Grammar:")
    for lhs, productions in GRAMMAR.items():
        print("  %s -> %s" % (lhs, " | ".join(" ".join(r) for r in productions)))
    print("\nTerminals: a b c d e   (example input: cabe)")
    print("Positions are counted from 0.")

    if "--demo" in sys.argv:
        for text in DEMO_INPUTS:
            parse_and_report(text)
        return

    while True:
        try:
            text = input("\nEnter input string (or 'exit'): ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        parse_and_report(text)


if __name__ == "__main__":
    main()
