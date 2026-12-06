import numpy as np
from datetime import datetime

from src.precise.database import (
    PreciseOrbitDatabase,
)

from src.precise.interpolation import (
    lagrange_interpolate,
)

from src.navigation.orbit_calculator import (
    SatellitePosition,
)

class PreciseOrbitCalculator:
    """
    Compute satellite positions and clock corrections from SP3 precise
    orbit products.

    Satellite coordinates and clock corrections are interpolated from
    surrounding SP3 epochs using Lagrange interpolation.
    """

    def __init__(
        self,
        db: PreciseOrbitDatabase,
        interpolation_order: int = 9,
    ):
        """
        Create a precise orbit calculator.

        Parameters
        ----------
        db : PreciseOrbitDatabase
            Database containing SP3 orbit records.

        interpolation_order : int, optional
            Number of surrounding samples used for interpolation.
            The default value of 9 corresponds to the commonly used
            9-point SP3 interpolation scheme.
        """
        self.db = db
        self.interpolation_order = interpolation_order

    def compute_position(
        self,
        sat_id: str,
        epoch: datetime,
    ) -> SatellitePosition:
        """
        Compute satellite ECEF coordinates from precise orbit data.

        The position is obtained by Lagrange interpolation of the
        surrounding SP3 orbit samples.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11, C19, R05).

        epoch : datetime
            Requested epoch.

        Returns
        -------
        SatellitePosition
            Satellite ECEF coordinates [m].

        Raises
        ------
        ValueError
            If insufficient SP3 records are available for the
            requested satellite.
        """

        records = self.db.get_surrounding(
            sat_id,
            epoch,
            self.interpolation_order,
        )

        if len(records) < 2:
            raise ValueError(
                f"No SP3 records for {sat_id}"
            )

        t0 = records[0].epoch

        times = np.array(
            [
                (
                    r.epoch - t0
                ).total_seconds()
                for r in records
            ]
        )

        target_time = (
            epoch - t0
        ).total_seconds()

        x = np.array(
            [r.x for r in records]
        )

        y = np.array(
            [r.y for r in records]
        )

        z = np.array(
            [r.z for r in records]
        )

        px = lagrange_interpolate(
            target_time,
            times,
            x,
        )

        py = lagrange_interpolate(
            target_time,
            times,
            y,
        )

        pz = lagrange_interpolate(
            target_time,
            times,
            z,
        )

        dt = 0.001

        vx = (
                     lagrange_interpolate(
                         target_time + dt,
                         times,
                         x,
                     )
                     -
                     lagrange_interpolate(
                         target_time - dt,
                         times,
                         x,
                     )
             ) / (2.0 * dt)

        vy = (
                     lagrange_interpolate(
                         target_time + dt,
                         times,
                         y,
                     )
                     -
                     lagrange_interpolate(
                         target_time - dt,
                         times,
                         y,
                     )
             ) / (2.0 * dt)

        vz = (
                     lagrange_interpolate(
                         target_time + dt,
                         times,
                         z,
                     )
                     -
                     lagrange_interpolate(
                         target_time - dt,
                         times,
                         z,
                     )
             ) / (2.0 * dt)

        return SatellitePosition(
            gnss_id=sat_id[0],
            sv_id=int(sat_id[1:]),
            x=px,
            y=py,
            z=pz,
            vx=vx,
            vy=vy,
            vz=vz,
        )

    def compute_clock(
            self,
            sat_id: str,
            epoch: datetime,
    ) -> float:
        """
        Interpolate precise satellite clock correction.

        Parameters
        ----------
        sat_id : str
            Satellite identifier.

        epoch : datetime
            Requested epoch.

        Returns
        -------
        float
            Satellite clock correction [s].
        """

        records = self.db.get_surrounding(
            sat_id,
            epoch,
            self.interpolation_order,
        )

        records = [
            r
            for r in records
            if r.clock is not None
        ]

        if len(records) < 2:
            raise ValueError(
                f"No clock data for {sat_id}"
            )

        t0 = records[0].epoch

        times = np.array(
            [
                (r.epoch - t0).total_seconds()
                for r in records
            ]
        )

        target_time = (
                epoch - t0
        ).total_seconds()

        clocks = np.array(
            [
                r.clock
                for r in records
            ]
        )

        return lagrange_interpolate(
            target_time,
            times,
            clocks,
        )