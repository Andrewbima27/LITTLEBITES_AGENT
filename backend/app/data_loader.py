from functools import lru_cache
from pathlib import Path

import pandas as pd


# Lokasi dataset di folder utama LITTLEBITES
BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_PATH = BASE_DIR / "dataset" / "food_dataset_bapanas_gabungan.xlsx"


def load_food_data():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATASET_PATH}"
        )

    return _read_food_data(DATASET_PATH, DATASET_PATH.stat().st_mtime_ns)


@lru_cache(maxsize=1)
def _read_food_data(path, modified_ns):
    """Share the read-only catalog until the workbook changes."""
    return pd.read_excel(
        path,
        sheet_name="data_lengkap"
    )


def get_food_list():
    df = load_food_data()

    foods = sorted(
        df["commodity"].dropna().unique().tolist()
    )

    return foods


def get_food_composition(food_name: str):
    df = load_food_data()

    result = df[
        df["commodity"].str.casefold() == food_name.casefold()
    ]

    if result.empty:
        return None

    records = result.to_dict(orient="records")

    # Mengubah nilai NaN dan tipe NumPy menjadi tipe Python
    cleaned_records = []

    for record in records:
        cleaned_record = {}

        for key, value in record.items():
            if pd.isna(value):
                cleaned_record[key] = None
            elif hasattr(value, "item"):
                cleaned_record[key] = value.item()
            else:
                cleaned_record[key] = value

        cleaned_records.append(cleaned_record)

    return cleaned_records
