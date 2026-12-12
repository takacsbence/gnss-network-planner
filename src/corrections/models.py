from dataclasses import dataclass, field
from pyspartn import SPARTNMessage
from datetime import datetime, timedelta
from typing import Any

IONO_QUAL_TECU = {
    0: None,
    1: 0.03,
    2: 0.05,
    3: 0.07,
    4: 0.14,
    5: 0.28,
    6: 0.56,
    7: 1.12,
    8: 2.24,
    9: 4.48,
    10: 8.96,
    11: 17.92,
    12: 35.84,
    13: 71.68,
    14: 143.36,
    15: None,
}

@dataclass
class SpartnMessage:
    """
    Wrapper around a decoded SPARTN message.

    Stores the original raw payload together with
    metadata such as epoch, message type, subtype
    and constellation information.
    """

    identity: str
    raw_data: bytes
    message: SPARTNMessage

    epoch: datetime | None = None

    message_type: int | None = None
    subtype: int | None = None

    @property
    def size_bytes(self) -> int:
        return len(self.raw_data)

    @property
    def is_ocb(self):
        return "OCB" in self.identity

    @property
    def is_hpac(self):
        return "HPAC" in self.identity

    @property
    def is_gad(self):
        return "GAD" in self.identity

    @property
    def constellation(self) -> str | None:
        if self.identity.endswith("-GPS"):
            return "GPS"
        if self.identity.endswith("-GAL"):
            return "GAL"
        if self.identity.endswith("-GLO"):
            return "GLO"
        if self.identity.endswith("-BEI"):
            return "BDS"
        return None


@dataclass
class SignalBias:
    """
    Code and phase bias correction for a
    specific GNSS signal.
    """
    code_signal: str | None = None
    phase_signal: str | None = None

    code_bias: float | None = None
    phase_bias: float | None = None

    continuity_indicator: int | None = None
    fix_indicator: int | None = None

@dataclass
class OCBSatelliteCorrection:
    """
    Satellite-specific SPARTN OCB correction.

    Contains orbit, clock and signal bias corrections
    for a single satellite and epoch.
    """
    sat_id: str
    epoch: datetime

    orbit_present: bool
    clock_present: bool
    bias_present: bool

    clock_correction: float | None = None

    user_range_error : float | None = None

    gps_iode: int | None = None
    glo_iode: int | None = None
    gal_iode: int | None = None
    bds_iode: int | None = None

    iode_continuity: int | None = None

    radial_correction: float | None = None
    along_correction: float | None = None
    cross_correction: float | None = None

    radial_rate: float | None = None
    along_rate: float | None = None
    cross_rate: float | None = None

    clock_rate: float | None = None
    clock_rate_rate: float | None = None

    signal_biases: list[SignalBias] | None = None

    @property
    def constellation(self) -> str:
        return self.sat_id[0]

    @property
    def prn(self) -> int:
        return int(self.sat_id[1:])

    def get_code_bias(self, signal: str) -> float:
        if not self.signal_biases:
            return 0.0

        for bias in self.signal_biases:
            if bias.code_signal == signal:
                return bias.code_bias or 0.0

        return 0.0

    def get_phase_bias(self, signal: str) -> float:
        if not self.signal_biases:
            return 0.0

        for bias in self.signal_biases:
            if bias.phase_signal == signal:
                return bias.phase_bias or 0.0

        return 0.0

    def get_iode(self) -> int | None:
        if self.constellation == "G":
            return self.gps_iode

        if self.constellation == "R":
            return self.glo_iode

        if self.constellation == "E":
            return self.gal_iode

        if self.constellation == "C":
            return self.bds_iode

        return None

    def get_clock_correction(
            self,
            epoch: datetime,
    ) -> float | None:
        """
        Evaluate SSR clock correction at epoch.

        Returns
        -------
        float | None
            Clock correction [m].
        """

        if self.clock_correction is None:
            return None

        dt = (
                epoch - self.epoch
        ).total_seconds()

        correction = self.clock_correction

        if self.clock_rate is not None:
            correction += self.clock_rate * dt

        if self.clock_rate_rate is not None:
            correction += (
                    self.clock_rate_rate
                    * dt * dt
            )

        return correction

@dataclass
class HPACSatelliteCorrection:
    """
    Satellite-specific HPAC ionospheric correction.

    Stores polynomial ionospheric coefficients and,
    when available, ionospheric grid correction values.
    """

    sat_id: str

    iono_qual: int | None = None

    # 1σ ionosphere uncertainity
    iono_sigma_tecu: float | None = None

    iono_model_size: int | None = None

    C00: float | None = None
    C01: float | None = None
    C10: float | None = None
    C11: float | None = None

    grid_values: list[float] = field(
        default_factory=list
    )

    @property
    def constellation(self) -> str:
        return self.sat_id[0]

    @property
    def prn(self) -> int:
        return int(self.sat_id[1:])

@dataclass
class HPACArea:
    """
    Decoded HPAC area.

    Contains tropospheric and ionospheric model
    metadata together with satellite-specific
    atmospheric correction records.
    """
    area_index: int
    epoch: datetime

    area_id: int | None = None

    tropo_block_present: int | None = None
    iono_block_present: int | None = None
    tropo_model_size: int | None = None
    tropo_eq_type: int | None = None
    tropo_qual: int | None = None
    tropo_sigma_m: float | None = None

    average_vert_hydro_delay: float | None = None

    T00: float | None = None
    T10: float | None = None
    T01: float | None = None
    T11: float | None = None

    iono_eq_type: int | None = None

    satellites: list[HPACSatelliteCorrection] = field(
        default_factory=list
    )

    def get_satellite(self, sat_id: str):
        """
        Return the correction record for a satellite.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11).

        Returns
        -------
        HPACSatelliteCorrection | None
            Matching correction record or None.
        """
        for sat in self.satellites:
            if sat.sat_id == sat_id:
                return sat

        return None

@dataclass
class GADArea:
    """
    SPARTN Geographic Area Definition (GAD).

    Defines the spatial extent and grid geometry
    of a correction area.
    """

    area_id: int

    epoch: datetime

    ref_latitude: float
    ref_longitude: float

    lat_node_count: int
    lon_node_count: int

    lat_spacing_deg: float
    lon_spacing_deg: float

    @property
    def north(self) -> float:
        return self.ref_latitude

    @property
    def south(self) -> float:
        return (
                self.ref_latitude
                - (self.lat_node_count - 1)
                * self.lat_spacing_deg
        )

    @property
    def west(self) -> float:
        return self.ref_longitude

    @property
    def east(self) -> float:
        return (
                self.ref_longitude
                + (self.lon_node_count - 1)
                * self.lon_spacing_deg
        )

    @property
    def centroid_latitude(self) -> float:
        return (
                self.north + self.south
        ) / 2.0

    @property
    def centroid_longitude(self) -> float:
        return (
                self.west + self.east
        ) / 2.0

    @property
    def width_deg(self) -> float:
        return self.east - self.west

    @property
    def height_deg(self) -> float:
        return self.north - self.south


@dataclass
class RtcmMessage:
    identity: str
    message: Any
    raw_data: bytes

    gps_week_start: datetime

    @property
    def epoch(self) -> datetime:
        return (
            self.gps_week_start
            + timedelta(seconds=self.message.DF385)
        )