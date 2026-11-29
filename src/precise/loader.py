from src.precise.database import (
    PreciseOrbitDatabase,
)

from src.io.sp3_reader import (
    read_sp3,
)


def load_precise_orbits(
    sp3_file: str,
) -> PreciseOrbitDatabase:
    """
    Load an SP3 file into a PreciseOrbitDatabase.
    """

    records = read_sp3(sp3_file)

    db = PreciseOrbitDatabase()

    for record in records:
        db.add(record)

    db.sort()

    return db