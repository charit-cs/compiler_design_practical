# Viva Questions and Answers

## Basic terminology
| Term | Meaning |
|---|---|
| Token | Smallest meaningful unit, e.g. `id`, `+` |
| CFG | Grammar with terminals, non-terminals, productions and a start symbol |
| Terminal | Symbol that appears in the input |
| Non-terminal | Symbol that is expanded by productions |
| Derivation | Replacing non-terminals step by step |
| Leftmost / rightmost derivation | The leftmost / rightmost non-terminal is replaced first |
| Sentential form | Any string derived from the start symbol |
| Sentence | Sentential form with terminals only |
| Parse tree | Tree picture of a derivation |
| Ambiguous grammar | Some sentence has two or more parse trees |
| Left recursion | `A -> A α` |
| Left factoring | Taking out a common prefix of alternatives |
| Handle | Substring to be reduced next in a reverse rightmost derivation |
| Viable prefix | Prefix of a right sentential form that does not go past the handle |
| Lookahead | Input symbols examined to make a decision |
| Augmented grammar | Grammar with an extra production `S' -> S` |
| Item | Production with a dot showing progress |
| Conflict | Two actions possible in the same situation |

## FIRST and FOLLOW
**FIRST(α)** is the set of terminals that can begin strings derived from α, plus `eps` if α can derive the empty string.

Rules:
1. FIRST of a terminal is the terminal itself.
2. If `A -> eps`, then `eps` is in FIRST(A).
3. For `A -> X1 X2 ... Xn`, add FIRST(X1) except `eps`. If X1 can derive `eps`, also look at X2, and so on. If all can, add `eps`.

**FOLLOW(A)** is the set of terminals that can appear immediately after A.

Rules:
1. `$` is in FOLLOW of the start symbol.
2. For `B -> α A β`, add FIRST(β) except `eps` to FOLLOW(A).
3. For `B -> α A`, or when β can derive `eps`, add FOLLOW(B) to FOLLOW(A).

`eps` is never in a FOLLOW set.

**Worked example** (`E -> T E'`, `E' -> + T E' | eps`, `T -> F T'`, `T' -> * F T' | eps`, `F -> ( E ) | id`):

| Non-terminal | FIRST | FOLLOW |
|---|---|---|
| E | `( id` | `) $` |
| E' | `+ eps` | `) $` |
| T | `( id` | `+ ) $` |
| T' | `* eps` | `+ ) $` |
| F | `( id` | `+ * ) $` |

---

## 1. Recursive Descent Parsing
**Q1. What is recursive descent parsing?**
A top-down method with one function for each non-terminal; the functions may call each other recursively.

**Q2. Why can it not handle left recursion?**
For `A -> A α`, function A calls itself before reading input, so it never stops.

**Q3. How is left recursion removed?**
`A -> A α | β` becomes `A -> β A'` and `A' -> α A' | eps`.

**Q4. Does recursive descent always need backtracking?**
No. If the lookahead decides the production, it is called predictive recursive descent. This practical is of that kind.

**Q5. What does `match()` do?**
It compares the current token with the expected terminal, advances if equal, and otherwise reports an error.

**Q6. How do you know the input is accepted?**
The start function returns without error and all input has been consumed.

## 2. Predictive (LL(1)) Parsing
**Q1. What does LL(1) mean?**
Left-to-right scan, Leftmost derivation, 1 symbol of lookahead.

**Q2. What are its components?**
Input buffer, stack, parsing table and driver program.

**Q3. When is a grammar LL(1)?**
For every pair `A -> α | β`: FIRST(α) and FIRST(β) are disjoint; at most one of them derives `eps`; and if β derives `eps`, FIRST(α) and FOLLOW(A) are disjoint.

**Q4. Why are FOLLOW sets needed?**
To know when to apply an `eps` production.

**Q5. Why is the right-hand side pushed in reverse?**
So that its leftmost symbol is on top and is processed first.

**Q6. Can an ambiguous or left recursive grammar be LL(1)?**
No.

## 3. Backtracking Parser
**Q1. What is backtracking?**
Undoing a choice that led to failure and trying another one.

**Q2. What must be restored?**
The input position and the productions recorded after the choice.

**Q3. What is the main disadvantage?**
Repeated work; the time can be exponential.

**Q4. Why does your grammar need backtracking?**
Alternatives share a prefix (`c`, and `a`), so one symbol cannot decide between them.

**Q5. How can backtracking be avoided here?**
By left factoring: `S -> c A X`, `X -> d | e`, `A -> a B`, `B -> b | eps`.

**Q6. Why must the parser be able to return into a non-terminal that already succeeded?**
`A -> a` may match, but the symbol after A may then fail. `A -> a b` must still be tried.

## 4. Shift-Reduce Parsing
**Q1. What are the four actions?**
Shift, reduce, accept and error.

**Q2. What is a handle?**
A right-hand side occurrence whose reduction is a correct step of the rightmost derivation in reverse.

**Q3. What conflicts can occur?**
Shift-reduce and reduce-reduce.

**Q4. Is every matching right-hand side a handle?**
No. In `id + id * id`, `E + T` must not be reduced while `*` is the next symbol.

**Q5. Why is the stack useful?**
In shift-reduce parsing the handle always appears at the top of the stack.

**Q6. How does your program find the handle?**
The right-hand side is on top, the next input is in FOLLOW(A), and the symbol below can precede A.

## 5. Operator Precedence Parsing
**Q1. What is an operator grammar?**
One with no `eps` productions and no two adjacent non-terminals.

**Q2. What are FIRSTVT and LASTVT?**
The sets of terminals that can appear first, or last, among the terminals of strings derived from a non-terminal.

**Q3. What are the three relations?**
`<` yields precedence, `=` equal precedence, `>` takes precedence.

**Q4. How is associativity shown?**
Left associative: `+ > +`. Right associative: `^ < ^`.

**Q5. What are the disadvantages?**
Limited grammar class, difficulty with unary minus, and it may accept some invalid strings for certain grammars.

**Q6. What are precedence functions?**
Two functions f and g that store the table compactly as numbers. They lose the blank (error) entries. Not used in this program.

## 6. SLR(1) Parsing
**Q1. What is an LR(0) item?**
A production with a dot in the right-hand side.

**Q2. What do CLOSURE and GOTO do?**
CLOSURE adds productions of non-terminals that follow a dot. GOTO moves the dot over a symbol and takes the closure.

**Q3. Why augment the grammar?**
To have exactly one production whose completion means acceptance.

**Q4. When does SLR reduce by `A -> α`?**
When the item `A -> α .` is in the state and the next symbol is in FOLLOW(A).

**Q5. Why can SLR have conflicts on an unambiguous grammar?**
FOLLOW(A) is computed for the whole grammar, not for the particular state.

**Q6. What does the LR stack hold?**
States (the symbols are shown only for readability).

## 7. CLR(1) Parsing
**Q1. What is an LR(1) item?**
`[A -> α . β, a]`: an LR(0) item with a lookahead terminal.

**Q2. How is the lookahead computed in CLOSURE?**
For `[A -> α . B β, a]`, the new items of B get lookaheads FIRST(β a).

**Q3. When is the lookahead used?**
Only to decide a reduction, when the dot is at the end.

**Q4. Why is CLR more powerful than SLR?**
Its lookaheads are specific to each state.

**Q5. What is the disadvantage?**
Many more states and a larger table.

**Q6. Which grammar shows the difference?**
`S -> L = R | R`, `L -> * R | id`, `R -> L`: a conflict in SLR, none in CLR.

## 8. LALR(1) Parsing
**Q1. What is a core?**
The items of a state without their lookaheads.

**Q2. How is LALR built?**
Merge LR(1) states with the same core and unite their lookaheads.

**Q3. Can merging create conflicts?**
It can create reduce-reduce conflicts but not new shift-reduce conflicts.

**Q4. Why no new shift-reduce conflicts?**
Shifts depend only on the core. A state with the reducing lookahead also had the same shift item before merging.

**Q5. How do the state counts compare?**
SLR = LALR (both equal to the LR(0) count), and both are at most the CLR count.

**Q6. Which tools use LALR?**
YACC and Bison (by default).

**Q7. How does error detection differ from CLR?**
LALR may perform extra reductions before reporting the error, but does not shift the wrong symbol.

---

## Top-down and bottom-up parsing
| Top-down | Bottom-up |
|---|---|
| Builds the tree from root to leaves | Builds the tree from leaves to root |
| Leftmost derivation | Rightmost derivation in reverse |
| Main question: which production to expand? | Main question: what is the handle? |
| Cannot handle left recursion | Handles left recursion |
| Smaller class of grammars (without backtracking) | Larger class of grammars (LR) |
| Recursive descent, LL(1), backtracking | Shift-reduce, operator precedence, SLR, CLR, LALR |

## LL(1), SLR, LALR and CLR
| Feature | LL(1) | SLR(1) | LALR(1) | CLR(1) |
|---|---|---|---|---|
| Direction | Top-down | Bottom-up | Bottom-up | Bottom-up |
| Items used | None | LR(0) | Merged LR(1) | LR(1) |
| Decision based on | FIRST, FOLLOW | FOLLOW | Merged lookaheads | Exact lookaheads |
| Table size | Small | Small | Small (same states as SLR) | Large |
| Power (LR methods) | n/a | Least | Middle | Most |
| Conflicts | Multiple entries | S-R, R-R | S-R, R-R | S-R, R-R |
| Construction | Easy | Easy | Moderate | Costly |

Grammar classes: SLR(1) ⊂ LALR(1) ⊂ CLR(1) = LR(1). Every LL(1) grammar is also LR(1).

## The eight techniques compared
| Technique | Approach | Data used | Backtracks? | Main restriction |
|---|---|---|---|---|
| Recursive descent | Top-down | Call stack | Not in this version | No left recursion |
| LL(1) | Top-down | Stack and table | No | LL(1) grammar |
| Backtracking | Top-down | Call stack | Yes | No left recursion; can be slow |
| Shift-reduce | Bottom-up | Stack | Not in this version | Handle must be decidable |
| Operator precedence | Bottom-up | Precedence table | No | Operator grammar |
| SLR(1) | Bottom-up | LR(0) table | No | SLR(1) grammar |
| CLR(1) | Bottom-up | LR(1) table | No | LR(1) grammar |
| LALR(1) | Bottom-up | Merged table | No | LALR(1) grammar |
