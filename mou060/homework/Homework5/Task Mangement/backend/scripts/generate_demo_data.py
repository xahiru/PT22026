"""Write the committed demo CSV files. Run from the backend directory."""

import csv
from datetime import date, timedelta
from pathlib import Path

FIRST_NAMES = """
Amina Noah Sofia Liam Maya Ethan Nora Omar Leila Hugo
Ines Adam Sara Elias Hana Ivan Emma Karim Luna Owen
Chloe Yusuf Mira Felix Aisha Nathan Elena Samir Zoe Lucas
Nadia Theo Amira Oscar Layla Henry Yasmin Aaron Irene Malik
Clara Andre Dina Victor Rania Simon Farah Peter Lina Daniel
Salma Marco Julia Hassan Emily Tariq Alice Bilal Grace Rafael
Noor David Hanna Amir Priya Jonah Selma Cesar Aya Martin
Khaled Nina Boris Esme Walid Paula Idris Ruth Jamal Fiona
Yara Colin Huda Sven Mona Pavel Dalia Bruno Noura Keith
Sami Helen Farid Greta Nabil Willa Anas Kareem Zara Quentin
""".split()

LAST_NAMES = """
Haddad Bennett Costa Murphy Alvarez Rahman Petrov Nguyen Brooks Ibrahim
Keller Santos Duarte Novak Fischer Rossi Ahmed Kowalski Berg Okonkwo
Silva Moreau Delgado Ferreira Park
""".split()

TASK_TITLES = [
    "Draft the project brief",
    "Review open questions",
    "Update the status notes",
    "Prepare the next milestone",
    "File the completed checklist",
]
STATUSES = ["todo", "in_progress", "completed"]
PRIORITIES = ["low", "medium", "high"]


def main() -> None:
    if len(FIRST_NAMES) != 100:
        raise SystemExit(f"expected 100 first names, found {len(FIRST_NAMES)}")
    if len(set(FIRST_NAMES)) != 100:
        raise SystemExit("first names must be unique")
    if any(len(name) < 4 for name in LAST_NAMES):
        raise SystemExit("every last name must be at least 4 letters")

    data_dir = Path(__file__).resolve().parents[1] / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    people = []
    for index, first in enumerate(FIRST_NAMES):
        last = LAST_NAMES[index % len(LAST_NAMES)]
        people.append(
            {
                "full_name": f"{first} {last}",
                "email": f"{first}.{last}@gmail.com".lower(),
                "password": f"{last}2026",
            }
        )
    emails = [person["email"] for person in people]
    if len(set(emails)) != 100:
        raise SystemExit("email addresses must be unique")

    with (data_dir / "users.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["full_name", "email", "password"])
        writer.writeheader()
        writer.writerows(people)

    start = date(2026, 12, 14)
    with (data_dir / "tasks.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["owner_email", "title", "description", "status", "priority", "due_date"],
        )
        writer.writeheader()
        for user_index, person in enumerate(people):
            for task_index, title in enumerate(TASK_TITLES):
                sequence = user_index * len(TASK_TITLES) + task_index
                due = ""
                if task_index != 4:
                    due = (start + timedelta(days=sequence % 45)).isoformat()
                writer.writerow(
                    {
                        "owner_email": person["email"],
                        "title": title,
                        "description": f"{title} for {person['full_name']}.",
                        "status": STATUSES[sequence % len(STATUSES)],
                        "priority": PRIORITIES[(sequence + user_index) % len(PRIORITIES)],
                        "due_date": due,
                    }
                )
    print(f"wrote {len(people)} users and {len(people) * len(TASK_TITLES)} tasks")


if __name__ == "__main__":
    main()
