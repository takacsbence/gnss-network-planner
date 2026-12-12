import logging

from pathlib import Path
from datetime import datetime, timezone

import numpy as np

from src.navigation.loader import load_ephemerides
from src.navigation.orbit_calculator import OrbitCalculator

from src.precise.loader import (
    load_precise_orbits,
)

from src.precise.orbit_calculator import (
    PreciseOrbitCalculator,
)

# from src.precise.sp3_reader import read_sp3
# from src.precise.interpolation import interpolate_sp3_position

from src.corrections.loader import load_corrections
from src.corrections.ocb_correction import compute_orbit_correction

from src.antenna.transforms import com_to_apc, apc_to_com
from src.antenna.antex import load_antex

from src.corrections.loader_rtcm import load_rtcm_corrections

from src.utils.constants import SPEED_OF_LIGHT

from src.utils.logging_utils import setup_logging
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def main():
    setup_logging()

    nav_file = PROJECT_ROOT / "data" / "navigation" / "BRDC00IGS_R_20241440000_01D_MN.rnx"
    sp3_file = PROJECT_ROOT / "data" / "sp3" / "COD0OPSFIN_20241440000_01D_05M_ORB.SP3"
    spartn_file = PROJECT_ROOT / "data" / "corrections" / "20261010200418_.spartn"
    rtcm_file = PROJECT_ROOT / "data" / "corrections" / "SSRA00BKG02414414.rtcm3"

    antex_db = load_antex(
        PROJECT_ROOT
        / "data"
        / "antenna"
        / "igs20.atx"
    )
    logger.info(
        "Loaded %d antennas",
        len(antex_db.records),
    )

    nav_db = load_ephemerides(
        nav_file
    )

    logger.info(
        "Loaded %d ephemerides",
        len(nav_db),
    )

    precise_db = load_precise_orbits(
        sp3_file,
    )

    logger.info(
        "Loaded %d precise orbit records",
        len(precise_db),
    )

    corr_db = load_corrections(spartn_file)
    stats = corr_db.statistics()

    logger.info(
        "Loaded corrections: "
        "OCB=%d records (%d satellites), "
        "HPAC=%d records (%d areas), "
        "GAD=%d records (%d areas)",
        stats["ocb_records"],
        stats["ocb_satellites"],
        stats["hpac_records"],
        stats["hpac_area_ids"],
        stats["gad_records"],
        stats["gad_area_ids"],
    )

    approximate_date = datetime(
        2024,
        5,
        23,
        tzinfo=timezone.utc,
    )
    corr_db = load_rtcm_corrections(
        input_file=rtcm_file,
        approximate_date=approximate_date,
    )

    stats = corr_db.statistics()

    logger.info(
        "Loaded RTCM corrections: "
        "OCB=%d records (%d satellites)",
        stats["ocb_records"],
        stats["ocb_satellites"],
    )

    nav_calc = OrbitCalculator()

    precise_calc = PreciseOrbitCalculator(
        precise_db,
    )
    logger.info(
        "%-4s %12s %12s %12s %12s",
        "SAT",
        "DX[m]",
        "DY[m]",
        "DZ[m]",
        "DR[m]",
    )

    nav_errors = []
    ppp_errors = []

    for sat_id, corrections in corr_db.ocb.items():

        for corr in corrections[:1]:

            epoch = corr.epoch
            
            orbit_corr = corr_db.get_ocb_orbit(
                sat_id=sat_id,
                epoch=epoch,
            )

            if orbit_corr.get_iode() is None:
                continue

            eph = nav_db.get_by_iode(
                sat_id,
                orbit_corr.get_iode(),
                epoch,
            )

            if eph is None:
                logger.debug(
                    "Skipping %s: no ephemeris found",
                    sat_id,
                )
                continue

            if eph.iode is None:
                logger.debug(
                    "Skipping %s: no ephemeris iode found",
                    sat_id,
                )
                continue
            """
            logger.info(
                "%s "
                "RAC=(%.3f %.3f %.3f) "
                "IODE PPP corr=%s "
                "IODE eph=%s "
                "TOE=%s",
                sat_id,
                orbit_corr.radial_correction,
                orbit_corr.along_correction,
                orbit_corr.cross_correction,
                orbit_corr.get_iode(),
                eph.iode,
                eph.toe,
            )
            """




            nav_pos = nav_calc.compute_position(
                eph,
                epoch,
            )

            dxyz = compute_orbit_correction(
                nav_pos.pos,
                nav_pos.vel,
                orbit_corr,
            )

            if not precise_db.get_all(sat_id):
                logger.debug(
                    "Skipping %s: not present in SP3",
                    sat_id,
                )
                continue

            precise_pos = precise_calc.compute_position(
                sat_id,
                epoch,
            )


            if sat_id.startswith("G"):
                frequency = "G01"
            elif sat_id.startswith("E"):
                frequency = "E01"
            else:
                continue

            pco = antex_db.get_pco(
                sat_id=sat_id,
                epoch=epoch,
                frequency=frequency,
            )
            # Debug ANTEX selection

            svn = None

            if hasattr(pco, "svn"):
                svn = pco.svn
            elif hasattr(pco, "satellite_id"):
                svn = pco.satellite_id
            elif hasattr(pco, "antenna_id"):
                svn = pco.antenna_id

            logger.info(
                "%s epoch=%s "
                "SVN=%s "
                "PCO(N,E,U)=(%.4f %.4f %.4f) m",
                sat_id,
                epoch,
                svn,
                pco.north,
                pco.east,
                pco.up,
            )

            pco_vector = np.array([
                pco.north,
                pco.east,
                pco.up,
            ])

            sp3_apc = com_to_apc(
                position_ecef=precise_pos.pos,
                velocity_ecef=precise_pos.vel,
                pco=pco_vector,
            )

            corrected_pos = nav_pos.pos - dxyz

            nav_delta = (
                    nav_pos.pos
                    - sp3_apc
            )

            ppp_delta = (
                    corrected_pos
                    - sp3_apc
            )

            logger.info(
                "%s %s NAV=%.3f PPP=%.3f dXYZ=(%12.3f %12.3f %12.3f) PCO NEU=(%12.3f %12.3f %12.3f)",
                sat_id,
                epoch,
                np.linalg.norm(nav_delta),
                np.linalg.norm(ppp_delta),
                dxyz[0],
                dxyz[1],
                dxyz[2],
                pco.north,
                pco.east,
                pco.up,
            )

            # satellite clock correction
            nav_clock = (
                nav_calc.compute_clock_correction(
                    eph,
                    epoch,
                )
            )

            clock_corr = corr_db.get_ocb_clock(
                sat_id=sat_id,
                epoch=epoch,
            )

            if clock_corr is None:

                logger.debug(
                    "%s %s no PPP clock correction",
                    epoch,
                    sat_id,
                )
                continue

            ssr_clock = clock_corr.get_clock_correction(
                epoch
            )

            sp3_clock = (
                precise_calc.compute_clock(
                    sat_id,
                    epoch,
                )
            )

            dclock_nav = (
                    nav_clock
                    - sp3_clock
            )

            dclock_corr = (
                    nav_clock
                    + clock_corr.clock_correction / SPEED_OF_LIGHT
                    - sp3_clock
            )

            logger.info(
                "%-4s %12.3fm %12.3fm %12.3fm %12.3fm %12.3fm",
                sat_id,
                nav_clock * SPEED_OF_LIGHT,
                sp3_clock * SPEED_OF_LIGHT,
                ssr_clock,
                dclock_nav * SPEED_OF_LIGHT,
                dclock_corr * SPEED_OF_LIGHT,
            )

            """
            pp_error = np.linalg.norm(
                sat_pp.position - precise_pos
            )

            nav_errors.append(nav_error)
            ppp_errors.append(pp_error)

            print(
                f"{epoch} "
                f"{sat_id} "
                f"{nav_error:8.3f} m "
                f"{pp_error:8.3f} m"
            )
            """

    """
    print()
    print("Statistics")
    print(f"N = {len(nav_errors)}")

    print(
        f"Broadcast RMS : "
        f"{np.sqrt(np.mean(np.square(nav_errors))):.3f} m"
    )

    print(
        f"PPP RMS       : "
        f"{np.sqrt(np.mean(np.square(ppp_errors))):.3f} m"
    )

    print(
        f"Broadcast mean: "
        f"{np.mean(nav_errors):.3f} m"
    )

    print(
        f"PPP mean      : "
        f"{np.mean(ppp_errors):.3f} m"
    )
    """

if __name__ == "__main__":
    main()