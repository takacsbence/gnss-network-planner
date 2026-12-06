from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class SatellitePco:
    """
    Satellite phase center offset record from ANTEX.
    """

    prn: str
    svn: str

    frequency: str

    valid_from: datetime | None
    valid_until: datetime | None

    north: float
    east: float
    up: float