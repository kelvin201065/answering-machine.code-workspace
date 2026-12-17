"""Coding style, structure, and signature tests.

DO NOT MODIFY THIS FILE
"""

import ast
import inspect
from pathlib import Path
import re
import tokenize

import pytest

from answering_machine import answer_call as screener

TARGET_FILE = Path(screener.__file__)
SNAKE_CASE_RE = re.compile(r"^_?[a-z][a-z0-9_]*$|^__[a-z0-9_]+__$")
EXPECTED_PARAMS = ["caller_code", "same_area_code", "hour", "minute"]


def _read_source() -> str:
    return TARGET_FILE.read_text(encoding="utf-8")


def _parse_ast() -> ast.Module:
    return ast.parse(_read_source(), filename=str(TARGET_FILE))


def _get_top_level_functions(tree: ast.Module) -> list[ast.FunctionDef]:
    return [node for node in tree.body if isinstance(node, ast.FunctionDef)]


def _proficient_func_progress() -> tuple[int, int]:
    """Run all test_proficient_* checks from test_answer_call.py and return (passed, total)."""
    from tests import test_answer_call

    prof_tests = [
        fn
        for name, fn in inspect.getmembers(test_answer_call, inspect.isfunction)
        if name.startswith("test_proficient_")
    ]
    passed = 0
    for fn in prof_tests:
        try:
            fn()
            passed += 1
        except Exception:
            pass
    return passed, len(prof_tests)


_PROF_PASSED, _PROF_TOTAL = _proficient_func_progress()


@pytest.fixture(autouse=True)
def require_half_proficient_functionality():
    """Fail all style tests until at least half of proficient functional tests pass."""
    required = (_PROF_TOTAL + 1) // 2
    if _PROF_PASSED < required:
        pytest.fail(
            f"Style checks unlock once at least half of proficient functional tests pass "
            f"(currently passing {_PROF_PASSED}/{_PROF_TOTAL}; need at least {required})."
        )


# =====================================================================
# PROFICIENT STYLE & STRUCTURE TESTS
# =====================================================================


def test_style_proficient_line_length():
    """All lines should be 79 characters or fewer (PEP 8)."""
    violations = []
    for lineno, line in enumerate(_read_source().splitlines(), start=1):
        if len(line) > 79:
            violations.append(f"Line {lineno} is {len(line)} chars (max 79)")
    assert not violations, "Line length violations:\n" + "\n".join(violations)


def test_style_proficient_trailing_whitespace_and_eof_newline():
    """No trailing whitespace on lines, and file must end with a newline."""
    source = _read_source()
    assert source.endswith("\n"), "File must end with a single newline (\\n)."
    assert not source.endswith("\n\n"), (
        "File should end with a single newline, not multiple blank lines."
    )

    violations = []
    for lineno, line in enumerate(source.splitlines(), start=1):
        if line != line.rstrip(" \t"):
            violations.append(f"Line {lineno} has trailing whitespace")
    assert not violations, "Trailing whitespace found:\n" + "\n".join(violations)


def test_style_proficient_two_blank_lines_before_top_level_defs():
    """Top-level functions must be preceded by 2 blank lines (PEP 8)."""
    lines = _read_source().splitlines()
    tree = _parse_ast()
    violations = []

    for node in _get_top_level_functions(tree):
        start_line = (
            node.decorator_list[0].lineno
            if node.decorator_list
            else node.lineno
        )
        idx = start_line - 2
        blank_count = 0
        while idx >= 0 and lines[idx].strip() == "":
            blank_count += 1
            idx -= 1
        if idx >= 0 and blank_count != 2:
            violations.append(
                f"Function '{node.name}' on line {start_line} has "
                f"{blank_count} blank line(s) before it (expected 2)"
            )

    assert not violations, "Blank line spacing violations:\n" + "\n".join(violations)


def test_style_proficient_snake_case_naming():
    """All functions, parameters, and local variables must use snake_case."""
    tree = _parse_ast()
    violations = []

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if not SNAKE_CASE_RE.match(node.name):
                violations.append(
                    f"Line {node.lineno}: function '{node.name}' is not snake_case"
                )
            for arg in node.args.args:
                if not SNAKE_CASE_RE.match(arg.arg):
                    violations.append(
                        f"Line {arg.lineno}: parameter '{arg.arg}' is not snake_case"
                    )
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    if target.id.isupper():
                        continue
                    if not SNAKE_CASE_RE.match(target.id):
                        violations.append(
                            f"Line {node.lineno}: variable '{target.id}' is not snake_case"
                        )

    assert not violations, "Naming convention violations:\n" + "\n".join(violations)


def test_style_proficient_comma_and_operator_spacing():
    """Commas should be followed by a space; comparison operators should have
    spaces around them."""
    violations = []
    comparison_ops = {"==", "!=", "<=", ">=", "<", ">"}

    with TARGET_FILE.open("r", encoding="utf-8") as f:
        tokens = list(tokenize.generate_tokens(f.readline))

    for i, tok in enumerate(tokens):
        if tok.type == tokenize.OP and tok.string == ",":
            if i + 1 < len(tokens):
                next_tok = tokens[i + 1]
                if next_tok.type not in (
                    tokenize.NL,
                    tokenize.NEWLINE,
                    tokenize.COMMENT,
                ) and next_tok.string not in (")", "]", "}"):
                    if tok.end[0] == next_tok.start[0] and tok.end[1] == next_tok.start[1]:
                        violations.append(
                            f"Line {tok.start[0]}: missing space after comma"
                        )

        if tok.type == tokenize.OP and tok.string in comparison_ops:
            prev_tok = tokens[i - 1]
            next_tok = tokens[i + 1]
            if prev_tok.end[0] == tok.start[0] and prev_tok.end[1] == tok.start[1]:
                violations.append(
                    f"Line {tok.start[0]}: missing space before '{tok.string}'"
                )
            if tok.end[0] == next_tok.start[0] and tok.end[1] == next_tok.start[1]:
                violations.append(
                    f"Line {tok.start[0]}: missing space after '{tok.string}'"
                )

    assert not violations, "Spacing violations:\n" + "\n".join(violations)


def test_style_proficient_decision_comments():
    """Functions in answer_call.py should include at least 2 concise comments
    explaining key decision points (excluding starter TODO comments)."""
    tree = _parse_ast()
    funcs = _get_top_level_functions(tree)
    assert funcs, "No functions found in answer_call.py."

    func_ranges = [
        (fn.lineno, getattr(fn, "end_lineno", fn.lineno + 200))
        for fn in funcs
    ]

    meaningful_comments = []
    with TARGET_FILE.open("r", encoding="utf-8") as f:
        for tok in tokenize.generate_tokens(f.readline):
            if tok.type == tokenize.COMMENT:
                in_func = any(start <= tok.start[0] <= end for start, end in func_ranges)
                if in_func:
                    text = tok.string.lstrip("#").strip()
                    if text and not text.upper().startswith("TODO"):
                        meaningful_comments.append(text)

    assert len(meaningful_comments) >= 2, (
        f"Found {len(meaningful_comments)} explanatory comment(s) inside "
        "functions (expected at least 2 non-TODO comments explaining key "
        "decision points)."
    )


def test_style_proficient_signature_and_return_types():
    """answer_call() must define the 4 required parameters and return an
    actual bool (not 1/0) for valid inputs and str for invalid inputs."""
    sig = inspect.signature(screener.answer_call)
    actual_params = list(sig.parameters.keys())
    assert actual_params == EXPECTED_PARAMS, (
        f"Expected parameters {EXPECTED_PARAMS}, got {actual_params}."
    )

    valid_res = screener.answer_call("U", True, 9, 0)
    assert type(valid_res) is bool, (
        f"Expected return type bool for valid call, got {type(valid_res).__name__}."
    )

    err_res = screener.answer_call("U", True, -1, 0)
    assert type(err_res) is str, (
        f"Expected return type str for invalid input, got {type(err_res).__name__}."
    )


def test_style_proficient_uses_conditionals_and_compound_booleans():
    """Solution should use if statements and compound boolean operators
    (and / or) across answer_call() and any helper functions."""
    tree = _parse_ast()
    funcs = _get_top_level_functions(tree)
    assert funcs, "No functions found in answer_call.py."

    has_if = any(
        isinstance(n, ast.If)
        for fn in funcs
        for n in ast.walk(fn)
    )
    has_bool_op = any(
        isinstance(n, ast.BoolOp)
        for fn in funcs
        for n in ast.walk(fn)
    )

    assert has_if, "Solution must use conditional (if/elif/else) logic."
    assert has_bool_op, (
        "Solution should combine conditions with compound boolean "
        "operators ('and' / 'or')."
    )


# =====================================================================
# EXCEEDS STYLE TESTS (DOCSTRINGS & TYPE ANNOTATIONS)
# =====================================================================


def test_style_exceeds_module_docstring():
    """Module should include a top-level docstring."""
    tree = _parse_ast()
    docstring = ast.get_docstring(tree)
    assert docstring and docstring.strip(), (
        "answer_call.py is missing a module-level docstring at the top of the file."
    )


def test_style_exceeds_function_docstrings():
    """answer_call() and any helper functions must include descriptive docstrings."""
    tree = _parse_ast()
    funcs = _get_top_level_functions(tree)
    assert funcs, "No functions found in answer_call.py."

    violations = []
    for fn in funcs:
        docstring = ast.get_docstring(fn)
        if not docstring or len(docstring.strip()) < 15:
            violations.append(
                f"Function '{fn.name}' is missing a docstring (or it is too brief)."
            )
        elif "Brief Description" in docstring or "___[" in docstring:
            violations.append(
                f"Function '{fn.name}' still contains placeholder docstring text."
            )

    assert not violations, "Docstring violations:\n" + "\n".join(violations)


def test_style_exceeds_parameter_type_annotations():
    """All parameters of answer_call() and helper functions must have type annotations."""
    tree = _parse_ast()
    funcs = _get_top_level_functions(tree)
    assert funcs, "No functions found in answer_call.py."

    violations = []
    for fn in funcs:
        missing = [arg.arg for arg in fn.args.args if arg.annotation is None]
        if missing:
            violations.append(
                f"Function '{fn.name}' is missing type annotations for: {', '.join(missing)}"
            )

    assert not violations, "Parameter type annotation violations:\n" + "\n".join(violations)


def test_style_exceeds_return_type_annotations():
    """answer_call() and any helper functions must have return type annotations."""
    tree = _parse_ast()
    funcs = _get_top_level_functions(tree)
    assert funcs, "No functions found in answer_call.py."

    violations = [
        f"Function '{fn.name}' is missing a return type annotation."
        for fn in funcs
        if fn.returns is None
    ]
    assert not violations, "Return type annotation violations:\n" + "\n".join(violations)
