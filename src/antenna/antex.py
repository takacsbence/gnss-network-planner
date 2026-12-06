from datetime import datetime, timezone
from pathlib import Path

from .models import SatellitePco


class AntexDatabase:

    def __init__(self) -> None:

        self.records: dict[str, list[SatellitePco]] = {}

    def add_record(
        self,
        record: SatellitePco,
    ) -> None:

        self.records.setdefault(
            record.prn,
            [],
        ).append(record)

    def get_pco(
        self,
        sat_id: str,
        epoch: datetime,
        frequency: str = "G01",
    ) -> SatellitePco | None:
        """
        Return PCO for satellite and epoch.
        """

        for record in self.records.get(sat_id, []):

            if record.frequency != frequency:
                continue

            if (
                record.valid_from is not None
                and epoch < record.valid_from
            ):
                continue

            if (
                record.valid_until is not None
                and epoch > record.valid_until
            ):
                continue

            return record

        return None

def _parse_datetime(
    line: str,
) -> datetime:

    year = int(line[0:6])
    month = int(line[6:12])
    day = int(line[12:18])
    hour = int(line[18:24])
    minute = int(line[24:30])

    second = float(line[30:43])

    return datetime(
        year,
        month,
        day,
        hour,
        minute,
        int(second),
        tzinfo=timezone.utc,
    )


def load_antex(
    filename: str | Path,
) -> AntexDatabase:
    """
    Load ANTEX file.
    """

    db = AntexDatabase()

    with open(
        filename,
        "r",
        encoding="utf-8",
        errors="ignore",
    ) as f:

        lines = f.readlines()

    current_prn: str | None = None
    current_svn: str | None = None

    current_valid_from: datetime | None = None
    current_valid_until: datetime | None = None

    current_frequency: str | None = None

    inside_frequency = False

    for line in lines:

        if len(line) < 61:
            continue

        label = line[60:].strip()

        if label == "START OF ANTENNA":

            current_prn = None
            current_svn = None

            current_valid_from = None
            current_valid_until = None


        elif label == "TYPE / SERIAL NO":

            fields = line[:60].split()

            prn = None

            svn = None

            for field in fields:

                if (

                        len(field) == 3

                        and field[0] in "GERCJ"

                        and field[1:].isdigit()

                ):

                    prn = field


                elif (

                        len(field) == 4

                        and field[0] in "GERCJ"

                        and field[1:].isdigit()

                ):

                    svn = field

            current_prn = prn

            current_svn = svn

        elif label == "VALID FROM":

            current_valid_from = _parse_datetime(
                line,
            )

        elif label == "VALID UNTIL":

            current_valid_until = _parse_datetime(
                line,
            )

        elif label == "START OF FREQUENCY":

            current_frequency = line[:10].strip()
            inside_frequency = True

        elif (
            inside_frequency
            and label == "NORTH / EAST / UP"
        ):

            if current_prn is None:
                continue

            north = (
                float(line[0:10]) / 1000.0
            )

            east = (
                float(line[10:20]) / 1000.0
            )

            up = (
                float(line[20:30]) / 1000.0
            )

            db.add_record(
                SatellitePco(
                    prn=current_prn,
                    svn=current_svn or "",
                    frequency=current_frequency or "",
                    valid_from=current_valid_from,
                    valid_until=current_valid_until,
                    north=north,
                    east=east,
                    up=up,
                )
            )

        elif label == "END OF FREQUENCY":

            current_frequency = None
            inside_frequency = False

    return db