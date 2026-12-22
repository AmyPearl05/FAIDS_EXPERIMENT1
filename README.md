# FAIDS Experiment 1 — Student Records

**Student:** AMY PEARLINE  
**Roll number:** 25MVCSMR0461  
**Year & semester:** II-II  
**Section:** A  
**Subject:** Fundamentals of Artificial Intelligence & Data Analytics Lab

## Aim
Read marks from CSV, calculate totals, percentages and grades, enrich student records with REST API profile details (using a local JSON fallback), and export the combined data to JSON.

## Project files
- `main.py` — processing, calculations, API request and report.
- `students.csv` — sample marks input.
- `sample_api.json` — offline profile fallback.
- `combined_students.json` — generated output.

## Run
```bash
python -m pip install -r requirements.txt
python main.py
```

The program requests profile data from JSONPlaceholder. If the request cannot be completed, it looks for the matching ID in `sample_api.json`. Results are written to `combined_students.json`.

## Concepts
CSV reading, dictionaries, functions, grade assignment, exception handling, REST API requests and JSON input/output.
