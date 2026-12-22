"""Experiment 1: CSV-based student results with JSON and REST enrichment."""
import csv
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "students.csv"
BACKUP_PATH = ROOT / "sample_api.json"
OUTPUT_PATH = ROOT / "combined_students.json"
SUBJECTS = ("math", "science", "english", "computer")
API_ENDPOINT = "https://jsonplaceholder.typicode.com/users/{}"


def load_students():
    """Read student details and marks from the CSV file."""
    with CSV_PATH.open(newline="", encoding="utf-8") as source:
        students = []
        for row in csv.DictReader(source):
            students.append({
                "id": int(row["id"]),
                "name": row["name"].strip(),
                "marks": {subject: int(row[subject]) for subject in SUBJECTS},
            })
    return students


def calculate_results(students):
    """Add total, percentage, grade and pass/fail fields to each student."""
    maximum = len(SUBJECTS) * 100
    bands = ((90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"))
    for student in students:
        total = sum(student["marks"].values())
        percentage = round(total * 100 / maximum, 2)
        grade = next((label for limit, label in bands if percentage >= limit), "F")
        student.update(
            total=total,
            percentage=percentage,
            grade=grade,
            result="Pass" if grade != "F" else "Fail",
        )
    return students


def read_backup():
    """Return locally stored profile records, if the backup file is available."""
    if not BACKUP_PATH.exists():
        return []
    with BACKUP_PATH.open(encoding="utf-8") as source:
        return json.load(source)


def get_profile(student_id, backup):
    """Retrieve a profile from the API and fall back to the local JSON file."""
    try:
        reply = requests.get(API_ENDPOINT.format(student_id), timeout=8)
        reply.raise_for_status()
        profile = reply.json()
        if not isinstance(profile, dict) or not profile:
            raise ValueError("No profile returned")
        origin = "REST API"
    except (requests.RequestException, ValueError, TypeError):
        profile = next((item for item in backup if item.get("id") == student_id), {})
        origin = "local JSON" if profile else "not available"

    address = profile.get("address") or {}
    company = profile.get("company") or {}
    return {
        "email": profile.get("email", "N/A"),
        "phone": profile.get("phone", "N/A"),
        "city": address.get("city", "N/A"),
        "company": company.get("name", "N/A"),
        "source": origin,
    }


def attach_profiles(students):
    backup = read_backup()
    for student in students:
        student["additional_info"] = get_profile(student["id"], backup)
    return students


def write_json(students):
    with OUTPUT_PATH.open("w", encoding="utf-8") as destination:
        json.dump(students, destination, indent=2, ensure_ascii=False)


def print_report(students):
    print(f"{'ID':<5}{'Name':<19}{'Total':>7}{'Percent':>11}{'Grade':>8}{'Status':>9}")
    print("-" * 59)
    for item in students:
        print(
            f"{item['id']:<5}{item['name']:<19}{item['total']:>7}"
            f"{item['percentage']:>10.2f}%{item['grade']:>8}{item['result']:>9}"
        )
    if students:
        highest = max(students, key=lambda entry: entry["total"])
        print(f"\nHighest score: {highest['name']} ({highest['total']}/{len(SUBJECTS) * 100})")
    print(f"Combined records exported to {OUTPUT_PATH.name}")


def main():
    records = calculate_results(load_students())
    attach_profiles(records)
    write_json(records)
    print_report(records)


if __name__ == "__main__":
    main()
