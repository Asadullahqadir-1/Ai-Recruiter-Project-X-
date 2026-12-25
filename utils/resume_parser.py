from pathlib import Path

import pandas as pd

COLUMNS = ["name", "email", "experience", "skills", "location"]
OTHER_NAMES = {"years_of_experience": "experience", "experience_years": "experience"}


def parse_resumes(folder):
    """Read every CSV file in the folder into one table, with one row per email address."""
    files = sorted(Path(folder).glob("*.csv"))
    if not files:
        raise ValueError(f"There are no CSV files in {folder}.")
    tables = []
    for file in files:
        table = pd.read_csv(file).rename(columns=OTHER_NAMES)
        missing = [column for column in COLUMNS if column not in table]
        if missing:
            raise ValueError(f"{file.name} has no column called {', '.join(missing)}.")
        tables.append(table[COLUMNS])
    resumes = pd.concat(tables, ignore_index=True)
    resumes["experience"] = pd.to_numeric(resumes["experience"], errors="coerce")
    return resumes.dropna(subset=["name", "email"]).drop_duplicates("email", ignore_index=True)
