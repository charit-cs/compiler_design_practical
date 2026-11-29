"""
Practical 1: Recursive Descent Parser

Each non-terminal of the grammar is written as one Python function.
The functions call each other exactly as the productions say.

Grammar (left recursion already removed):
    E  -> T E'
    E' -> + T E' | - T E' | eps
    T  -> F T'
    T' -> * F T' | / F T' | eps
    F  -> ( E ) | id

Run:
    python recursive_descent.py          (interactive)
    python recursive_descent.py --demo   (sample test cases)
"""

import re
import sys

GRAMMAR_TEXT = """  E  -> T E'
  E' -> + T E' | - T E' | eps
  T  -> F T'
  T' -> * F T' | / F T' | eps
  F  -> ( E ) | id"""

SYMBOLS = {"+", "-", "*", "/", "(", ")"}

DEMO_INPUTS = ["id+id*id", "(a+b)*c-10/d", "x", "id+*id", "(id+id", "id id", "", "a@b"]


def tokenize(text):
    """Turn the input into tokens. Every name or whole number becomes 'id'."""
    tokens = []
    for word in re.findall(r"\w+|\S", text, re.ASCII):
        if re.fullmatch(r"[A-Za-z_]\w*|\d+", word, re.ASCII):
            tokens.append("id")
        elif word in SYMBOLS:
            tokens.append(word)
        else:
            raise ValueError("invalid symbol '%s' in input" % word)
    return tokens


class ParseError(Exception):
    """Raised as soon as the input cannot match the grammar."""


class RecursiveDescentParser:
    def __init__(self, tokens):
        self.tokens = tokens + ["$"]   # '$' marks the end of input
        self.pos = 0                   # current input position
        self.depth = 0                 # only used to indent the trace

    def current(self):
        return self.tokens[self.pos]

    def log(self, message):
        remaining = " ".join(self.tokens[self.pos:])
        print("  %-42s %s" % ("| " * self.depth + message, remaining))

    def match(self, expected):
        """Consume one terminal, or report a syntax error."""
        if self.current() != expected:
            self.error("'%s'" % expected)
        self.log("match '%s'" % expected)
        self.pos += 1

    def error(self, expected):
        found = "end of input" if self.current() == "$" else "'%s'" % self.current()
        raise ParseError("expected %s but found %s at token %d"
                         % (expected, found, self.pos + 1))

    # ---------------- one function per non-terminal ----------------

    def E(self):                       # E -> T E'
        self.log("E  -> T E'")
        self.depth += 1
        self.T()
        self.E_prime()
        self.depth -= 1

    def E_prime(self):                 # E' -> + T E' | - T E' | eps
        if self.current() in ("+", "-"):
            operator = self.current()
            self.log("E' -> %s T E'" % operator)
            self.depth += 1
            self.match(operator)
            self.T()
            self.E_prime()
            self.depth -= 1
        else:
            self.log("E' -> eps")

    def T(self):                       # T -> F T'
        self.log("T  -> F T'")
        self.depth += 1
        self.F()
        self.T_prime()
        self.depth -= 1

    def T_prime(self):                 # T' -> * F T' | / F T' | eps
        if self.current() in ("*", "/"):
            operator = self.current()
            self.log("T' -> %s F T'" % operator)
            self.depth += 1
            self.match(operator)
            self.F()
            self.T_prime()
            self.depth -= 1
        else:
            self.log("T' -> eps")

    def F(self):                       # F -> ( E ) | id
        if self.current() == "(":
            self.log("F  -> ( E )")
            self.depth += 1
            self.match("(")
            self.E()
            self.match(")")
            self.depth -= 1
        elif self.current() == "id":
            self.log("F  -> id")
            self.depth += 1
            self.match("id")
            self.depth -= 1
        else:
            self.error("'(' or 'id'")

    def parse(self):
        self.E()
        # The whole input must be used up.
        if self.current() != "$":
            self.error("end of input")


def parse_and_report(text):
    """Parse one string, print the trace and the verdict. Returns True/False."""
    print("\nInput: %r" % text)
    try:
        parser = RecursiveDescentParser(tokenize(text))
        print("  %-42s %s" % ("PRODUCTION / ACTION", "REMAINING INPUT"))
        print("  " + "-" * 62)
        parser.parse()
    except (ValueError, ParseError) as problem:
        print("  Syntax error: %s" % problem)
        print("Result: REJECTED")
        return False
    except RecursionError:
        print("  Error: input is nested too deeply")
        print("Result: REJECTED")
        return False
    print("Result: ACCEPTED")
    return True


def main():
    print("=" * 66)
    print("Practical 1: Recursive Descent Parsing")
    print("=" * 66)
    print("Grammar:")
    print(GRAMMAR_TEXT)
    print("\nAny name or whole number counts as 'id' (example: a+b*10).")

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
