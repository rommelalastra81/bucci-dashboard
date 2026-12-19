from pathlib import Path

import pandas as pd

class AttendanceData:

    def __init__(self, csv_path: Path):
            self.csv_path = csv_path

    def load_data(self, dates: list) -> pd.DataFrame:

        dfs = [pd.read_csv(self.csv_path.parent / f"{d}.csv") for d in dates]
        first_name_counts = [df["first_name"].count() for df in dfs]

        return first_name_counts