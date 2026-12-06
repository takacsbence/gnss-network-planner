from dataclasses import dataclass, field
from datetime import datetime

from src.corrections.models import (
    OCBSatelliteCorrection,
    HPACArea,
    GADArea,
    HPACSatelliteCorrection,
)

import logging

logger = logging.getLogger(__name__)

@dataclass
class CorrectionDatabase:

    ocb: dict[str, list[OCBSatelliteCorrection]] = field(
        default_factory=dict
    )

    hpac: dict[int, list[HPACArea]] = field(
        default_factory=dict
    )

    gad: dict[int, list[GADArea]] = field(
        default_factory=dict
    )

    def add_ocb(
        self,
        correction: OCBSatelliteCorrection,
    ) -> None:
        """
        Add a single OCB satellite correction to the database.

        Parameters
        ----------
        correction : OCBSatelliteCorrection
            OCB correction to be stored.
        """

        self.ocb.setdefault(
            correction.sat_id,
            []
        ).append(correction)

    def add_ocb_list(
        self,
        corrections: list[OCBSatelliteCorrection],
    ) -> None:
        """
        Add multiple OCB satellite corrections to the database.

        Parameters
        ----------
        corrections : list[OCBSatelliteCorrection]
            List of OCB corrections.
        """
        for corr in corrections:
            self.add_ocb(corr)

    def get_ocb(
            self,
            sat_id: str,
            epoch: datetime,
            max_age_seconds: float = 300.0,
    ) -> OCBSatelliteCorrection | None:
        """
        Return the most recent OCB correction valid at the
        requested epoch.
        """

        corrections = self.ocb.get(
            sat_id,
            [],
        )

        candidates = [
            corr
            for corr in corrections
            if corr.epoch <= epoch
        ]

        if not candidates:
            return None

        corr = max(
            candidates,
            key=lambda c: c.epoch,
        )

        age = (
                epoch - corr.epoch
        ).total_seconds()

        if age > max_age_seconds:
            return None

        return corr

    def get_ocb_orbit(
            self,
            sat_id: str,
            epoch: datetime,
            iode: int | None = None,
            max_age_seconds: float = 3000.0,
    ) -> OCBSatelliteCorrection | None:
        """
        Return the most recent OCB record containing
        orbit corrections for the requested satellite.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11).

        epoch : datetime
            Requested epoch.

        max_age_seconds : float
            Maximum permitted correction age.

        Returns
        -------
        OCBSatelliteCorrection | None
            Matching orbit correction record or None.
        """

        corrections = self.ocb.get(
            sat_id,
            [],
        )

        candidates = []

        for corr in corrections:

            if corr.epoch > epoch:
                continue

            if not corr.orbit_present:
                continue

            if iode is not None:
                if corr.get_iode() != iode:
                    continue

            candidates.append(corr)

        if not candidates:
            return None

        corr = max(
            candidates,
            key=lambda c: c.epoch,
        )

        age = (
                epoch - corr.epoch
        ).total_seconds()

        if age > max_age_seconds:
            return None

        return corr

    def get_ocb_clock(
            self,
            sat_id: str,
            epoch: datetime,
            max_age_seconds: float = 300.0,
    ) -> OCBSatelliteCorrection | None:
        """
        Return the most recent OCB record containing
        clock corrections for the requested satellite.

        Parameters
        ----------
        sat_id : str
            Satellite identifier (e.g. G01, E11).

        epoch : datetime
            Requested epoch.

        max_age_seconds : float
            Maximum permitted correction age.

        Returns
        -------
        OCBSatelliteCorrection | None
            Matching clock correction record or None.
        """

        corrections = self.ocb.get(
            sat_id,
            [],
        )

        candidates = []

        for corr in corrections:

            if corr.epoch > epoch:
                continue

            if not corr.clock_present:
                continue

            candidates.append(corr)

        if not candidates:
            return None

        corr = max(
            candidates,
            key=lambda c: c.epoch,
        )

        age = (
                epoch - corr.epoch
        ).total_seconds()

        if age > max_age_seconds:
            return None

        return corr

    def get_ocb_bias(
            self,
            sat_id: str,
            epoch: datetime,
            max_age_seconds: float = 300.0,
    ) -> OCBSatelliteCorrection | None:
        """
        Return the most recent OCB bias correction for a satellite.
        """

        corrections = self.ocb.get(
            sat_id,
            [],
        )

        if not corrections:
            return None

        candidates = []

        for corr in corrections:
            if corr.epoch > epoch:
                continue

            if not corr.bias_present:
                continue

            age = (epoch - corr.epoch).total_seconds()
            if age > max_age_seconds:
                continue

            candidates.append(corr)

        if not candidates:
            return None

        return max(candidates, key=lambda c: c.epoch)

    def add_hpac_area(
            self,
            area: HPACArea,
    ) -> None:
        """
        Add a decoded HPAC area to the database.
        """
        self.hpac.setdefault(
            area.area_id,
            []
        ).append(area)

    def add_hpac_list(
            self,
            areas: list[HPACArea],
    ) -> None:
        """
        Add multiple HPAC areas to the database.
        """
        for area in areas:
            self.add_hpac_area(area)

    def get_hpac(
            self,
            area_id: int,
            epoch: datetime,
            sat_id: str | None = None,
            max_age_seconds: float = 3600.0,
    ) -> HPACArea | None:
        """
        Return the most recent HPAC area valid at the requested
        epoch.

        Optionally restrict the search to HPAC areas containing
        corrections for a specific satellite.

        Parameters
        ----------
        area_id : int
            SPARTN area identifier.
        epoch : datetime
            Requested epoch.
        sat_id : str | None
            Optional satellite identifier.
        max_age_seconds : float
            Maximum permitted age of the correction.

        Returns
        -------
        HPACArea | None
            Matching HPAC area or None.
        """
        areas = self.hpac.get(area_id, [])

        candidates = []

        for area in areas:

            if area.epoch > epoch:
                continue

            if sat_id is not None:

                sat = area.get_satellite(sat_id)

                if sat is None:
                    continue

            candidates.append(area)

        if not candidates:
            return None

        area = max(
            candidates,
            key=lambda a: a.epoch,
        )

        age = (epoch - area.epoch).total_seconds()

        if age > max_age_seconds:
            return None

        return area

    def get_hpac_satellite(
            self,
            area_id: int,
            sat_id: str,
            epoch: datetime,
    ) -> HPACSatelliteCorrection | None:
        """
        Return a satellite-specific HPAC correction.

        Parameters
        ----------
        area_id : int
            SPARTN area identifier.
        sat_id : str
            Satellite identifier.
        epoch : datetime
            Requested epoch.

        Returns
        -------
        HPACSatelliteCorrection | None
            Matching satellite correction or None.
        """
        area = self.get_hpac(
            area_id,
            epoch,
            sat_id=sat_id,
        )

        if area is None:
            return None

        return area.get_satellite(sat_id)

    def add_gad(
            self,
            area: GADArea,
    ) -> None:
        """
        Add a decoded GAD area to the database.
        """

        self.gad.setdefault(
            area.area_id,
            []
        ).append(area)

    def add_gad_list(
            self,
            areas: list[GADArea],
    ) -> None:
        """
        Add multiple GAD areas to the database.
        """

        for area in areas:
            self.add_gad(area)

    def get_gad(
            self,
            area_id: int,
            epoch: datetime,
            max_age_seconds: float = 3600.0,
    ) -> GADArea | None:
        """
        Return the most recent GAD area valid at the requested
        epoch.

        Parameters
        ----------
        area_id : int
            SPARTN area identifier.
        epoch : datetime
            Requested epoch.
        max_age_seconds : float
            Maximum permitted age of the area definition.

        Returns
        -------
        GADArea | None
            Matching GAD area or None.
        """
        areas = self.gad.get(area_id, [])

        candidates = [
            area
            for area in areas
            if area.epoch <= epoch
        ]

        if not candidates:
            return None

        area = max(
            candidates,
            key=lambda a: a.epoch,
        )

        age = (
                epoch - area.epoch
        ).total_seconds()

        if age > max_age_seconds:
            return None

        return area

    def get_gad_epochs(
            self,
    ) -> list[datetime]:
        """
        Return all unique GAD epochs stored in the database.

        Returns
        -------
        list[datetime]
            Sorted list of epochs.
        """

        epochs = set()

        for areas in self.gad.values():
            for area in areas:
                epochs.add(area.epoch)

        return sorted(epochs)

    def get_gad_areas(self, epoch):
        """
        Return all GAD areas belonging to the specified epoch.

        Parameters
        ----------
        epoch : datetime

        Returns
        -------
        list[GADArea]
            GAD areas for the requested epoch.
        """
        result = []

        for areas in self.gad.values():
            for area in areas:
                if area.epoch == epoch:
                    result.append(area)

        return result

    def statistics(self) -> dict[str, int]:
        """
        Return summary statistics about the stored SPARTN corrections.

        Returns
        -------
        dict[str, int]
            Dictionary containing the number of stored OCB, HPAC and
            GAD records, together with the number of satellites and
            area identifiers present in the database.

            Keys:
            - ocb_satellites
            - ocb_records
            - hpac_area_ids
            - hpac_records
            - gad_area_ids
            - gad_records
        """
        return {
            "ocb_satellites": len(self.ocb),
            "ocb_records": sum(
                len(corrs)
                for corrs in self.ocb.values()
            ),
            "hpac_area_ids": len(self.hpac),
            "hpac_records": sum(
                len(areas)
                for areas in self.hpac.values()
            ),
            "gad_area_ids": len(self.gad),
            "gad_records": sum(
                len(areas)
                for areas in self.gad.values()
            ),
        }