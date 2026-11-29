from pathlib import Path
from datetime import datetime, timezone

from src.precise.loader import (
    load_precise_orbits,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT /
    "data" /
    "sp3" /
    "COD0OPSFIN_20263130000_01D_05M_ORB.SP3"
)

some_epoch = datetime(
    2026,
    11,
    9,
    12,
    10,
    0,
    tzinfo=timezone.utc,
)


def main():

    db = load_precise_orbits(INPUT_FILE)

    print(f"Records: {len(db)}")

    satellites = list(db.satellites())

    print(f"Satellites: {len(satellites)}")

    record = db.get_closest(
        "G01",
        some_epoch,
    )

    print(record)


if __name__ == "__main__":
    main()