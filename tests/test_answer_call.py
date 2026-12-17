"""Functional and edge-case unit tests for answer_call().

DO NOT MODIFY THIS FILE
"""

from answering_machine.answer_call import answer_call

HOUR_ERROR = "Error: hours must be between 0 and 24."
MINUTE_ERROR = "Error: minute must be between 0 and 59."


# =====================================================================
# PROFICIENT FUNCTIONAL TESTS
# =====================================================================


def test_proficient_unknown_same_area_code_daytime():
    """Unknown caller in the same area code during allowed hours is answered."""
    assert answer_call("U", True, 9, 0) is True


def test_proficient_unknown_different_area_code_daytime():
    """Unknown caller in a different area code during allowed hours is ignored."""
    assert answer_call("U", False, 14, 0) is False


def test_proficient_unknown_same_area_code_late_night():
    """Unknown caller after 10:00 PM is ignored even in the same area code."""
    assert answer_call("U", True, 23, 50) is False


def test_proficient_unknown_different_area_code_early_morning():
    """Unknown caller in a different area code before 7:00 AM is ignored."""
    assert answer_call("U", False, 6, 30) is False


def test_proficient_telemarketer_same_area_code_daytime():
    """Telemarketer in the same area code during allowed hours is ignored."""
    assert answer_call("T", True, 10, 40) is False


def test_proficient_telemarketer_different_area_code_daytime():
    """Telemarketer in a different area code during allowed hours is ignored."""
    assert answer_call("T", False, 15, 15) is False


def test_proficient_telemarketer_night():
    """Telemarketer during quiet hours is ignored."""
    assert answer_call("T", True, 2, 0) is False


def test_proficient_friend_same_area_code_daytime():
    """Friend in the same area code during allowed hours is answered."""
    assert answer_call("F", True, 12, 30) is True


def test_proficient_friend_different_area_code_daytime():
    """Friend in a different area code during allowed hours is answered."""
    assert answer_call("F", False, 10, 0) is True


def test_proficient_friend_early_morning():
    """Friend before 7:00 AM is ignored during quiet hours."""
    assert answer_call("F", True, 5, 45) is False


def test_proficient_relative_same_area_code_daytime():
    """Relative in the same area code during allowed hours is answered."""
    assert answer_call("R", True, 18, 20) is True


def test_proficient_relative_different_area_code_daytime():
    """Relative in a different area code during allowed hours is answered."""
    assert answer_call("R", False, 19, 0) is True


def test_proficient_relative_late_night():
    """Relative after 10:00 PM is ignored during quiet hours."""
    assert answer_call("R", True, 23, 10) is False


def test_proficient_invalid_hour_negative():
    """Negative hour returns the hours range error message."""
    assert answer_call("U", True, -1, 50) == HOUR_ERROR


def test_proficient_invalid_hour_above_24():
    """Hour greater than 24 returns the hours range error message."""
    assert answer_call("F", True, 25, 0) == HOUR_ERROR


def test_proficient_invalid_minute_negative():
    """Negative minute returns the minute range error message."""
    assert answer_call("R", True, 10, -5) == MINUTE_ERROR


def test_proficient_invalid_minute_above_59():
    """Minute greater than 59 returns the minute range error message."""
    assert answer_call("T", True, 10, 70) == MINUTE_ERROR


# =====================================================================
# EXCEEDS FUNCTIONAL TESTS (BOUNDARIES, MIDNIGHT, PRIORITY, CASE)
# =====================================================================


def test_exceeds_exact_7am_start_answered():
    """7:00 AM sharp (hour=7, minute=0) is inside allowed hours."""
    assert answer_call("F", False, 7, 0) is True
    assert answer_call("U", True, 7, 0) is True


def test_exceeds_6_59am_before_start_ignored():
    """6:59 AM (hour=6, minute=59) is still quiet hours and ignored."""
    assert answer_call("F", True, 6, 59) is False
    assert answer_call("R", True, 6, 59) is False


def test_exceeds_exact_10pm_cutoff_answered():
    """10:00 PM sharp (hour=22, minute=0) is still inside allowed hours."""
    assert answer_call("R", False, 22, 0) is True
    assert answer_call("U", True, 22, 0) is True


def test_exceeds_10_01pm_after_cutoff_ignored():
    """10:01 PM (hour=22, minute=1) is past the cutoff and ignored."""
    assert answer_call("F", True, 22, 1) is False
    assert answer_call("R", True, 22, 1) is False


def test_exceeds_midnight_hour_0_ignored():
    """0:00 (midnight start of day) is quiet hours and ignored."""
    assert answer_call("F", True, 0, 0) is False
    assert answer_call("R", True, 0, 30) is False


def test_exceeds_midnight_hour_24_minute_0_ignored():
    """24:00 (midnight end of day) is valid quiet hours and ignored."""
    assert answer_call("F", True, 24, 0) is False
    assert answer_call("R", False, 24, 0) is False


def test_exceeds_hour_24_with_nonzero_minute_invalid():
    """Hour 24 with minute > 0 (e.g., 24:05) is out of range."""
    assert answer_call("F", True, 24, 5) == HOUR_ERROR
    assert answer_call("U", True, 24, 1) == HOUR_ERROR


def test_exceeds_validation_priority_hour_before_minute():
    """When both hour and minute are invalid, hour is validated first."""
    assert answer_call("F", True, -2, 75) == HOUR_ERROR
    assert answer_call("R", False, 26, -10) == HOUR_ERROR


def test_exceeds_lowercase_caller_codes():
    """Lowercase caller codes ('u', 'f', 'r', 't') behave like uppercase."""
    assert answer_call("f", False, 12, 0) is True
    assert answer_call("r", False, 15, 0) is True
    assert answer_call("u", True, 11, 30) is True
    assert answer_call("u", False, 11, 30) is False
    assert answer_call("t", True, 11, 30) is False
