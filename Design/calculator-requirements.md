# Requirements: Simple Calculator Program

| Field | Value |
|---|---|
| Document | Requirements for a simple calculator |
| Status | Draft |
| Date | 2026-12-28 |
| Location | `Design/calculator-requirements.md` |

## 1. Purpose

Provide a small program that performs basic arithmetic on two numbers, entered by a user, and shows the result. It is a practice program for the FDE practice repository. It has no real users and handles no real money.

## 2. Scope

**In scope**

- Four basic operations: addition, subtraction, multiplication, division.
- Input of two numbers and one operator.
- Display of the result.
- Clear error messages for invalid input and division by zero.
- A repeat loop so the user can calculate again without restarting the program.
- Automated tests for the arithmetic and the input handling.

**Out of scope**

- Scientific functions (square root, trigonometry, logarithms, powers).
- Expression parsing such as `2 + 3 * 4` with operator precedence.
- Memory functions, history, or saved sessions.
- A graphical user interface or a web interface.
- Currency, unit conversion, or any rounding rules for money.

## 3. Users

| User | Need |
|---|---|
| A learner running the program in a terminal | Enter two numbers, pick an operation, see the answer, and understand any error. |
| A reviewer reading the code | Clear, small functions that are easy to test. |

## 4. Functional requirements

Each requirement has an ID so tests and reviews can refer to it.

| ID | Requirement |
|---|---|
| FR-1 | The program shall prompt the user for a first number. |
| FR-2 | The program shall prompt the user for a second number. |
| FR-3 | The program shall accept integers and decimal numbers, such as `4`, `-2`, and `3.5`. |
| FR-4 | The program shall prompt the user to choose one operation: `+`, `-`, `*`, or `/`. |
| FR-5 | The program shall compute the chosen operation on the two numbers and display the result. |
| FR-6 | When the operation is division and the second number is `0`, the program shall display an error message and shall not crash. |
| FR-7 | When an input is not a number, the program shall display an error message and ask again for that input. |
| FR-8 | When the operator is not one of `+`, `-`, `*`, `/`, the program shall display an error message and ask again. |
| FR-9 | After each result, the program shall ask whether to calculate again. `y` starts a new calculation. `n` exits. |
| FR-10 | The program shall exit cleanly when the user chooses `n`, or presses Ctrl+C. |

## 5. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 | **Language and runtime.** Python 3, using only the standard library, so it runs with no extra installs. The repository's existing `requirements.txt` is for tests only. |
| NFR-2 | **Platform.** Runs in a terminal on Windows, macOS, and Linux. |
| NFR-3 | **Startup and response.** Each result appears immediately after the user presses Enter. |
| NFR-4 | **Readability.** Arithmetic lives in plain functions that take numbers and return numbers, with no input or output inside them. |
| NFR-5 | **Testability.** Every arithmetic function and the input parser can be tested without typing at a keyboard. |
| NFR-6 | **Precision.** Results follow standard floating-point behaviour. The program shall display whole-number results without a trailing `.0` (for example, `4` rather than `4.0`). |

## 6. Interaction flow

```
Start
  |
  v
Ask first number --(not a number)--> show error, ask again
  |
  v
Ask second number --(not a number)--> show error, ask again
  |
  v
Ask operator --(not + - * /)--> show error, ask again
  |
  v
Operator is "/" and second number is 0 ? --yes--> show error, go to "Again?"
  |
  no
  v
Compute and show result
  |
  v
Again? (y/n) --y--> back to "Ask first number"
  |
  n
  v
Exit
```

Example session:

```
First number: 12
Second number: 4
Operator (+ - * /): /
Result: 3

Calculate again? (y/n): n
Goodbye.
```

## 7. Error messages

| Situation | Message shown |
|---|---|
| Non-number input | `That is not a number. Please enter a number such as 4 or 3.5.` |
| Unknown operator | `Unknown operator. Use +, -, *, or /.` |
| Division by zero | `Cannot divide by zero.` |
| Invalid answer to "Calculate again?" | `Please answer y or n.` |

## 8. Suggested design

| File | Contents |
|---|---|
| `calculator.py` | The arithmetic functions `add`, `subtract`, `multiply`, `divide`, and the `calculate(a, b, op)` dispatcher. Division by zero raises a `ZeroDivisionError` with the message above. |
| `calculator.py` (same file) | `parse_number(text)` returns a float or raises `ValueError`. `parse_operator(text)` returns the operator or raises `ValueError`. |
| `calculator.py` (same file) | `main()` runs the prompt loop and handles errors. Guarded by `if __name__ == "__main__":`. |
| `tests/test_calculator.py` | Tests for every requirement ID below. |

A single file is enough for this scope. Split it only if it grows beyond about 150 lines.

## 9. Acceptance criteria and test cases

| Test | Input | Expected result | Covers |
|---|---|---|---|
| Add integers | `2 + 3` | `5` | FR-5 |
| Subtract | `10 - 4` | `6` | FR-5 |
| Multiply | `6 * 7` | `42` | FR-5 |
| Divide | `12 / 4` | `3` | FR-5 |
| Decimal input | `3.5 + 1` | `4.5` | FR-3 |
| Negative input | `-2 * 3` | `-6` | FR-3 |
| Whole-number display | `2.0 + 2` | `4` (no `.0`) | NFR-6 |
| Divide by zero | `5 / 0` | Error message, no crash | FR-6 |
| Non-number | `abc` | Error message, prompt repeats | FR-7 |
| Bad operator | `%` | Error message, prompt repeats | FR-8 |
| Repeat | `y` at the again prompt | New calculation starts | FR-9 |
| Exit | `n` at the again prompt | Program exits | FR-10 |
| Invalid again-answer | `maybe` | `Please answer y or n.`, prompt repeats | FR-9 |

Acceptance: all tests pass with `python -m pytest -q`, and the program runs end to end by hand with the example session in section 6.

## 10. Assumptions and open questions

- **Assumption:** the user works in a terminal, so no GUI is needed.
- **Assumption:** the program handles one calculation at a time, not chains such as `2 + 3 + 4`.
- **Open question:** should the result be rounded to a fixed number of decimal places (for example, 2)? This document assumes no rounding beyond standard float display.
- **Open question:** should the program accept `x` or `×` as a multiply sign, and `÷` as divide? This document says no; only `*` and `/`.
