# Answering Machine Conditional Unit Challenge

A Python 3 conditional logic (`if`/`elif`/`else`) challenge with automated unit and style tests.  
**Your job**: Program Python to automatically decide whether to answer incoming phone calls based on the [rules](#rules) and [coding style expectations](#coding-style--exceeds-expectations) below.

---

## Rules for Work on This Challenge
* You may **NOT** use AI tools to generate code for this challenge.
* You may **NOT** share solutions or strategies with other students.
* You **MAY** consult official documentation and course references:
  * [Python 3 Docs](https://docs.python.org/3/)
  * [PEP 8 Style Guide](https://peps.python.org/pep-0008/)
  * [Real Python](https://realpython.com/)
  * [W3Schools Python Tutorial](https://www.w3schools.com/python/)
* You **MAY** ask your teacher for help troubleshooting VS Code, Poetry, `pytest`, or Git/GitHub setup issues.
* **WARNING: DO NOT EDIT ANY FILE EXCEPT `answering_machine/answer_call.py` OR YOU WILL LOSE CREDIT.**

---

## Setup & Workflow Instructions
1. Clone your assigned repository to your computer.
2. Open the VS Code Workspace `answering-machine.code-workspace`.
3. Make sure the Microsoft Python extension is installed in VS Code.
4. Open a new terminal in VS Code and run:
   * `poetry env activate`
   * `poetry update`
5. Open the Command Palette (`Ctrl+Shift+P` or `Cmd+Shift+P`), search for **`Python: Select Interpreter`**, and choose the interpreter labeled **`poetry`** on the right.
6. Run `pytest` in the terminal to confirm your test environment works:
   * You should see initial failures across `test_answer_call.py` and `test_style.py` before you begin coding.
   * If `pytest` does not run, verify that Poetry is installed and re-select the Poetry Python interpreter.
7. Open `answering_machine/answer_call.py` and implement the `answer_call()` function.
   * Add the 4 required parameters in the exact order listed under [Inputs](#inputs).
   * You are welcome to decompose your logic into clean helper functions if you wish—just keep all code inside `answering_machine/answer_call.py` and preserve the exact `answer_call()` signature.
8. Test your function interactively using the `if __name__ == "__main__":` block at the bottom of `answer_call.py`, and run `pytest` frequently as you build.
9. Commit and push your progress incrementally with clear, descriptive commit messages:
   * `git add answering_machine/answer_call.py`
   * `git commit -m "Implement input validation and quiet hours check"`
   * `git push origin main`
   * *Pushing to GitHub automatically runs the autograding workflow and generates your score report under the **Actions** tab.*

---

## Rules

### Proficient Rules (Core Functionality)
* **Invalid Inputs (Check First):**
  * If `hour` is less than `0` or greater than `24`, return `"Error: hours must be between 0 and 24."`
  * If `minute` is less than `0` or greater than `59`, return `"Error: minute must be between 0 and 59."`
* **Quiet Hours (Override All Callers):**
  * If it is before 7:00 AM or after 10:00 PM, do **not** answer (`False`), regardless of who is calling.
* **Caller Rules (During Allowed Hours):**
  * **Telemarketer (`"T"`):** Never answer (`False`).
  * **Friend (`"F"`) or Relative (`"R"`):** Always answer (`True`).
  * **Unknown Caller (`"U"`):** Answer (`True`) only if `same_area_code` is `True`; otherwise do not answer (`False`).

### Additional (Exceeds) Rules
To earn an **Exceeds (4/4)** in Functionality, your solution must also handle these exact edge cases:
* **Exact 7:00 AM Start:** 
  * Calls at `6:59` (`hour=6, minute=59`) **should not** be answered (`False`)
  * calls at `7:00` sharp (`hour=7, minute=0`) **should** be answered (`True`)
* **Exact 10:00 PM Cutoff:** 
  * Calls at `22:00` (10:00 PM sharp) **should** be answered (`True`, assuming caller rules pass), 
  * while calls at `22:01` or later **should not** be answered (`False`).
* **Midnight (`0` and `24`):** Both `0` (`0:00`) and `24` (`24:00`) represent midnight and **should not** be answered (`False`). 
  * However, `24` is only valid when `minute` is `0`—any non-zero minute with hour `24` (such as `24:05`) is invalid and must return `"Error: hours must be between 0 and 24."`
* **Validation Priority:** If **both** `hour` and `minute` are invalid, validate `hour` first and return the hour error message.
* **Case-Insensitive Caller Codes:** Lowercase caller codes (`"u"`, `"f"`, `"r"`, `"t"`) must work the same as uppercase.

---

## Inputs & Outputs

### Inputs
`answer_call(caller_code, same_area_code, hour, minute)` receives four arguments:
* **`caller_code`** (`str`):
  * `"U"` = Unknown caller
  * `"F"` = Friend
  * `"R"` = Relative
  * `"T"` = Telemarketer
* **`same_area_code`** (`bool`):
  * `True` = Same area code as yours
  * `False` = Different area code as yours
* **`hour`** (`int`): Current hour in 24-hour (military) time (`0`–`24`)
  * Examples: 
    * `0` = 12:00 AM (midnight)
    * `7` = 7:00 AM
    * `12` = 12:00 PM (noon)
    * `14` = 2:00 PM
    * `22` = 10:00 PM
    * `24` = 12:00 AM (end of day)
* **`minute`** (`int`): Current minute (`0`–`59`)

### Outputs
`answer_call()` returns a single value (`bool` or `str`):
* `True` (`bool`) — Answer the call
* `False` (`bool`) — Do not answer the call
* `"Error: hours must be between 0 and 24."` (`str`) — If `hour` is out of range (or `hour == 24` with `minute > 0`)
* `"Error: minute must be between 0 and 59."` (`str`) — If `minute` is out of range

---

## Examples

| `caller_code` | `same_area_code` | `hour` | `minute` | Expected Output | Notes |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `"U"` | `True` | `9` | `0` | `True` | Unknown, same area code, daytime |
| `"U"` | `False` | `14` | `0` | `False` | Unknown, different area code |
| `"U"` | `True` | `23` | `50` | `False` | After 10:00 PM |
| `"T"` | `True` | `10` | `40` | `False` | Telemarketer (never answer) |
| `"F"` | `False` | `10` | `0` | `True` | Friend, daytime |
| `"F"` | `False` | `7` | `0` | `True` | Exact 7:00 AM boundary (Exceeds) |
| `"F"` | `False` | `6` | `59` | `False` | Before 7:00 AM boundary (Exceeds) |
| `"R"` | `False` | `22` | `0` | `True` | Exact 10:00 PM boundary (Exceeds) |
| `"R"` | `False` | `22` | `1` | `False` | After 10:00 PM boundary (Exceeds) |
| `"F"` | `True` | `24` | `0` | `False` | Midnight `24:00` (Exceeds) |
| `"F"` | `True` | `24` | `5` | `"Error: hours must be between 0 and 24."` | Invalid hour `24` with minutes (Exceeds) |
| `"U"` | `True` | `-1` | `50` | `"Error: hours must be between 0 and 24."` | Negative hour |
| `"T"` | `True` | `10` | `70` | `"Error: minute must be between 0 and 59."` | Minute > 59 |

---

## Coding Style & Exceeds Expectations

Your submission is evaluated on both **Functionality** and **Coding Style** (each scored out of 4):

### Proficient Coding Style (PEP 8 & Structure)
NOTE: Style checks unlock once at least half of the proficient functional tests (9 / 17) are passing
* **Naming:** Use descriptive `snake_case` names for all functions, parameters, and variables.
* **Formatting:** Follow PEP 8 spacing rules—maximum line length of **79 characters**, spaces around comparison operators (`==`, `<`, `>=`) and after commas, **2 blank lines** before top-level function definitions, no trailing whitespace, and a single newline at the end of the file.
* **Control Flow:** Use conditional statements (`if`/`elif`/`else`) combined with compound boolean operators (`and`, `or`) rather than deeply nested logic.
* **Comments:** Include at least 2 concise comments (outside of starter `# TODO` notes) explaining key decision points in your logic.

### Exceeds Coding Style
* **Docstrings:** Write a clear module docstring at the top of `answer_call.py` and complete docstrings (with `Args:` and `Returns:`) for `answer_call()` and any helper functions.
* **Type Annotations:** Add Python type hints to all function parameters and return types.

<details>
<summary><strong>Click to view examples of Docstrings and Type Annotations</strong></summary>

<br>

```python
# Use | when a parameter accepts more than one type (int or float)
def apply_tax(amount: int | float, tax_rate: float) -> float:
    """Calculates the total price after applying sales tax.

    Args:
        amount: The base price before tax (int or float).
        tax_rate: The tax rate as a decimal (for example, 0.08).

    Returns:
        The final price including tax.
    """
    tax = amount * tax_rate
    return amount + tax


# Use -> None when a function does not return a value (omit Returns: in the docstring)
def log_receipt(total: float, is_paid: bool) -> None:
    """Prints a formatted receipt line to the console.

    Args:
        total: The final dollar amount to display.
        is_paid: Whether payment has been completed.
    """
    status = "PAID" if is_paid else "UNPAID"
    print(f"Total: ${total:.2f} [{status}]")

```
</details>

---
## Grading Rubric (4-Point Scale)

Applied independently to **Functionality & Data Structures** and **Coding Style & Code Structure**:
* **0 / 4:** No tests pass (or unauthorized files were modified).
* **1 / 4:** Half or fewer of the proficient tests pass.
* **2 / 4:** More than half of the proficient tests pass.
* **3 / 4:** All proficient tests pass.
* **4 / 4:** All proficient **and** exceeds tests pass.
