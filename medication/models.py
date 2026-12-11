"""Предметні сутності модуля прийому ліків."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import ClassVar


@dataclass(frozen=True)
class Medication:
    code: str
    name: str


@dataclass(frozen=True)
class MedicationSchedule:
    medication: Medication
    dose: str
    first_at: datetime
    INTERVAL: ClassVar[timedelta] = timedelta(hours=6)


@dataclass(frozen=True)
class Intake:
    schedule: MedicationSchedule
    taken_at: datetime
