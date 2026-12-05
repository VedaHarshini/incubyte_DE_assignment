
import csv
from pathlib import Path

data_path = Path("data/raw")

files = [
    "IND(in).csv",
    "USA(in).csv",
    "AUS(Sheet1).csv"
]

for file in files:
    print(f"\n{'=' * 50}")
    print(f"FILE: {file}")
    print("=" * 50)

    with open(data_path / file, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        print("\nColumns:")
        print(reader.fieldnames)

        print("\nRecords:")
        for row in reader:
            print(row)
