from pathlib import Path

import pandas as pd


class GradeData:
    """Loads and validates student grade data from a CSV file."""

    def __init__(self, csv_path: Path):
        self.csv_path = csv_path

    def load(self) -> pd.DataFrame:
        grades = pd.read_csv(self.csv_path)
        grades.columns = grades.columns.str.strip()
        required_columns = {"name", "grade"}
        missing_columns = required_columns.difference(grades.columns)

        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"CSV is missing required columns: {missing}")

        grades = grades.loc[:, ["name", "grade"]].copy()
        grades["grade"] = pd.to_numeric(grades["grade"], errors="coerce")

        if grades.empty:
            raise ValueError("CSV contains no grade records")
        if grades["name"].isna().any() or grades["grade"].isna().any():
            raise ValueError("CSV contains missing or non-numeric grade values")
        if (grades["grade"] < 1).any() or (grades["grade"] > 5).any():
            raise ValueError("Grades must be between 1 and 5")

        return grades
