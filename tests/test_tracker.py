from datetime import datetime, timedelta

import pytest

from medication import IntakeIntervalError, Medication, MedicationTracker

START = datetime(2026, 12, 11, 8, 0)


@pytest.fixture
def tracker():
    journal = MedicationTracker("Демо-пацієнт")
    journal.add_medication(Medication("A", "Препарат А"), "Умовна доза", START)
    return journal


def test_add_medication():
    journal = MedicationTracker("Пацієнт")
    medication = Medication("A", "Препарат А")
    schedule = journal.add_medication(medication, "Умовна доза", START)
    assert schedule.medication == medication
    assert schedule.dose == "Умовна доза"
    assert schedule.first_at == START
    assert journal.history("A") == ()


def test_mark_intake(tracker):
    intake = tracker.mark_intake("A", START)
    assert intake.taken_at == START
    assert intake.schedule.medication.code == "A"
    assert tracker.history("A") == (intake,)


def test_next_intake(tracker):
    assert tracker.next_intake("A") == START
    actual = START + timedelta(minutes=20)
    tracker.mark_intake("A", actual)
    assert tracker.next_intake("A") == actual + timedelta(hours=6)


def test_interval_violation(tracker):
    tracker.mark_intake("A", START)
    with pytest.raises(IntakeIntervalError, match="Прийом зарано"):
        tracker.mark_intake("A", START + timedelta(hours=5, minutes=59, seconds=59))
    assert len(tracker.history("A")) == 1
    assert tracker.next_intake("A") == START + timedelta(hours=6)


def test_exactly_six_hours(tracker):
    tracker.mark_intake("A", START)
    boundary = START + timedelta(hours=6)
    assert tracker.mark_intake("A", boundary).taken_at == boundary
    assert len(tracker.history("A")) == 2


def test_different_medications_independent(tracker):
    tracker.add_medication(Medication("B", "Препарат Б"), "Умовна доза", START)
    tracker.mark_intake("A", START)
    tracker.mark_intake("B", START + timedelta(minutes=1))
    assert tracker.next_intake("A") == START + timedelta(hours=6)
    assert tracker.next_intake("B") == START + timedelta(hours=6, minutes=1)


def test_over_six_hours_and_midnight(tracker):
    tracker.mark_intake("A", START + timedelta(hours=14))
    actual = START + timedelta(hours=21)
    tracker.mark_intake("A", actual)
    assert tracker.next_intake("A") == actual + timedelta(hours=6)


def test_duplicate_medication_rejected(tracker):
    tracker.mark_intake("A", START)
    with pytest.raises(ValueError, match="уже додано"):
        tracker.add_medication(Medication("A", "Препарат А"), "Інша доза", START)
    assert len(tracker.history("A")) == 1


def test_before_first_scheduled_time(tracker):
    with pytest.raises(IntakeIntervalError):
        tracker.mark_intake("A", START - timedelta(seconds=1))
    assert tracker.history("A") == ()


def test_unknown_medication(tracker):
    with pytest.raises(KeyError):
        tracker.next_intake("unknown")
