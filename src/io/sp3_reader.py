from datetime import datetime, timezone

from src.precise.models import (
    PreciseOrbitRecord,
)


def read_sp3(
    sp3_file: str,
) -> list[PreciseOrbitRecord]:
    """
    Read an SP3 precise orbit file.

    Parameters
    ----------
    sp3_file : str
        Path to the SP3 file.

    Returns
    -------
    list[PreciseOrbitRecord]
        Parsed orbit records.
    """

    records = []

    current_epoch = None

    with open(
        sp3_file,
        "r",
        encoding="ascii",
    ) as f:

        for line in f:

            # ----------------------------------------------------------
            # Epoch record
            # ----------------------------------------------------------

            if line.startswith("*"):

                year = int(line[3:7])
                month = int(line[8:10])
                day = int(line[11:13])

                hour = int(line[14:16])
                minute = int(line[17:19])

                second = float(line[20:31])

                current_epoch = datetime(
                    year,
                    month,
                    day,
                    hour,
                    minute,
                    int(second),
                    int(
                        (second - int(second))
                        * 1e6
                    ),
                    tzinfo=timezone.utc,
                )

            # ----------------------------------------------------------
            # Position record
            # ----------------------------------------------------------

            elif line.startswith("P"):

                if current_epoch is None:
                    continue

                sat_id = line[1:4].strip()

                try:

                    x = float(
                        line[4:18]
                    ) * 1000.0

                    y = float(
                        line[18:32]
                    ) * 1000.0

                    z = float(
                        line[32:46]
                    ) * 1000.0

                except ValueError:
                    continue

                clock = None

                clock_field = line[46:60].strip()

                if (
                    clock_field
                    and clock_field
                    != "999999.999999"
                ):
                    clock = (
                        float(clock_field)
                        * 1e-6
                    )

                records.append(
                    PreciseOrbitRecord(
                        gnss_id=sat_id[0],
                        sv_id=int(sat_id[1:]),
                        epoch=current_epoch,
                        x=x,
                        y=y,
                        z=z,
                        clock=clock,
                    )
                )

    return records