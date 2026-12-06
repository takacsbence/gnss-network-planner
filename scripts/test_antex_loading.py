from pathlib import Path
from datetime import datetime, timezone
import numpy as np

from src.antenna.antex import load_antex


PROJECT_ROOT = Path(__file__).resolve().parent.parent

antex_db = load_antex(
    PROJECT_ROOT
    / "data"
    / "antenna"
    / "igs20.atx"
)

print("PRN count:", len(antex_db.records))

for prn, records in sorted(antex_db.records.items())[:10]:
    print(prn, len(records))

epoch = datetime(
        2026,
        10,
        10,
        20,
        8,
        25,
        tzinfo=timezone.utc,
    )
sat_id = "E33"

pco = antex_db.get_pco(
    sat_id=sat_id,
    epoch=epoch,
    frequency="E05",
)

print(pco)

if pco is None:
    raise ValueError(
        f"No PCO found for {sat_id}"
    )

offset = np.array([
    pco.north,
    pco.east,
    pco.up,
])

print(offset)