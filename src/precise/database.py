from collections import defaultdict
from datetime import datetime
from src.precise.models import PreciseOrbitRecord

class PreciseOrbitDatabase:
    """
    In-memory database of precise orbit records.

    SP3 orbit records are grouped by satellite identifier
    (e.g. G01, E11, C19, R05).

    The database provides efficient access to all records of a
    satellite, retrieval of the record closest to a given epoch
    and access to surrounding records required for interpolation.
    """

    def __init__(self):
        """
        Create an empty precise orbit database.
        """
        self._satellites = defaultdict(list)

    def add(
        self,
        record: PreciseOrbitRecord,
    ):
        """
        Add a precise orbit record to the database.

        Parameters
        ----------
        record : PreciseOrbitRecord
            Precise orbit record to be stored.
        """

        self._satellites[
            record.sat_id
        ].append(record)

    def sort(self):
        """
        Sort records of each satellite by epoch.

        This should be called once after all SP3 records
        have been loaded.
        """

        for records in self._satellites.values():

            records.sort(
                key=lambda r: r.epoch
            )

    def get_all(
        self,
        sat_id: str,
    ) -> list[PreciseOrbitRecord]:
        """
        Return all orbit records of a satellite.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11, C19, R05).

        Returns
        -------
        list[PreciseOrbitRecord]
            Orbit records sorted by epoch.
        """

        return self._satellites.get(
            sat_id,
            [],
        )

    def satellites(
            self,
    ) -> list:
        """
        Return all satellites present in the database.

        Returns
        -------
        iterable[str]
            Collection of satellite identifiers.
        """

        return self._satellites.keys()

    def __len__(self):
        """
        Return the total number of orbit records.

        Returns
        -------
        int
            Number of records stored in the database.
        """

        return sum(
            len(records)
            for records in self._satellites.values()
        )

    def get_closest(
            self,
            sat_id: str,
            epoch: datetime,
    )-> PreciseOrbitRecord | None:
        """
        Return the record closest to the requested epoch.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11, C19, R05).

        epoch : datetime
            Epoch of interest.

        Returns
        -------
        PreciseOrbitRecord | None
            Orbit record with the closest epoch or None if the
            satellite is not present in the database.
        """

        records = self.get_all(sat_id)

        if not records:
            return None

        return min(
            records,
            key=lambda r: abs(
                (r.epoch - epoch).total_seconds()
            ),
        )

    def get_surrounding(
            self,
            sat_id: str,
            epoch: datetime,
            n: int = 9,
    ) -> list[PreciseOrbitRecord]:
        """
        Return orbit records surrounding a requested epoch.

        The returned records are intended for interpolation.
        If fewer than ``n`` records are available, all records
        of the satellite are returned.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11, C19, R05).

        epoch : datetime
            Requested interpolation epoch.

        n : int, optional
            Number of surrounding samples to return.
            Default is 9.

        Returns
        -------
        list[PreciseOrbitRecord]
            Orbit records surrounding the requested epoch.
        """

        records = self.get_all(sat_id)

        if len(records) < n:
            return records

        idx = min(
            range(len(records)),
            key=lambda i: abs(
                (
                        records[i].epoch
                        - epoch
                ).total_seconds()
            ),
        )

        half = n // 2

        start = max(
            0,
            idx - half,
        )

        end = start + n

        if end > len(records):
            end = len(records)
            start = end - n

        return records[start:end]

