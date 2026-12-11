"""Бізнес-логіка журналу одного пацієнта."""
from datetime import datetime

from .models import Intake, Medication, MedicationSchedule


class IntakeIntervalError(ValueError):
    """Спроба прийому раніше дозволеного часу."""


class MedicationTracker:
    def __init__(self, patient: str) -> None:
        self.patient = patient
        self._schedules: dict[str, MedicationSchedule] = {}
        self._intakes: dict[str, list[Intake]] = {}

    def add_medication(self, medication: Medication, dose: str,
                       first_at: datetime) -> MedicationSchedule:
        if medication.code in self._schedules:
            raise ValueError("Препарат уже додано до схеми")
        schedule = MedicationSchedule(medication, dose, first_at)
        self._schedules[medication.code] = schedule
        self._intakes[medication.code] = []
        return schedule

    def next_intake(self, code: str) -> datetime:
        schedule = self._schedules[code]
        history = self._intakes[code]
        if not history:
            return schedule.first_at
        return history[-1].taken_at + schedule.INTERVAL

    def mark_intake(self, code: str, taken_at: datetime) -> Intake:
        earliest = self.next_intake(code)
        if taken_at < earliest:
            raise IntakeIntervalError(
                f"Прийом зарано: дозволено з {earliest:%Y-%m-%d %H:%M:%S}"
            )
        intake = Intake(self._schedules[code], taken_at)
        self._intakes[code].append(intake)
        return intake

    def history(self, code: str) -> tuple[Intake, ...]:
        return tuple(self._intakes[code])
