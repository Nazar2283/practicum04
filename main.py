"""Демонстрація трьох юз-кейсів варіанта 3."""
from datetime import datetime, timedelta

from medication import IntakeIntervalError, Medication, MedicationTracker


def main() -> None:
    tracker = MedicationTracker("Демо-пацієнт")
    start = datetime(2026, 12, 11, 8, 0)
    medication = Medication("M01", "Препарат А")

    print("1. Додати препарат зі схемою")
    schedule = tracker.add_medication(medication, "Умовна доза", start)
    print(f"{schedule.medication.name}; {schedule.dose}; "
          f"перший прийом: {schedule.first_at:%d.%m.%Y %H:%M}; інтервал 6 год")

    print("\n2. Відмітити прийом")
    first = tracker.mark_intake(medication.code, start)
    print(f"Прийом зафіксовано: {first.taken_at:%d.%m.%Y %H:%M}")
    try:
        tracker.mark_intake(medication.code, start + timedelta(hours=5))
    except IntakeIntervalError as error:
        print(f"Відхилено: {error}")
    second = tracker.mark_intake(medication.code, start + timedelta(hours=6))
    print(f"Рівно через 6 годин: {second.taken_at:%d.%m.%Y %H:%M} — прийнято")

    print("\n3. Показати час наступного прийому")
    print(f"Наступний прийом: {tracker.next_intake(medication.code):%d.%m.%Y %H:%M}")
    print(f"Кількість зафіксованих прийомів: {len(tracker.history(medication.code))}")


if __name__ == "__main__":
    main()
