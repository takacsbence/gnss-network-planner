from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class PreciseOrbitRecord:
    """
    Single SP3 orbit record.
    """

    gnss_id: str
    sv_id: int

    epoch: datetime

    x: float
    y: float
    z: float

    clock: float | None = None

    def __post_init__(self):

        if self.epoch.tzinfo is None:
            raise ValueError(
                "epoch must be timezone-aware"
            )

        if self.epoch.tzinfo != timezone.utc:
            raise ValueError(
                "epoch must be UTC"
            )

    @property
    def constellation(self) -> str:
        return self.gnss_id

    @property
    def prn(self) -> int:
        return self.sv_id

    @property
    def sat_id(self) -> str:
        return f"{self.gnss_id}{self.sv_id:02d}"
