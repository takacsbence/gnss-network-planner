from src.corrections.models import (
    OCBSatelliteCorrection,
    SignalBias,
)
from pyspartn.spartnhelpers import (
    timetag2date,
    convert_timetag,
)

import logging

logger = logging.getLogger("ublox_ppp.run_positioning")

URE_MAP = {
    0: None,
    1: 0.01,
    2: 0.02,
    3: 0.05,
    4: 0.10,
    5: 0.30,
    6: 1.00,
    7: 3.00,    # see comment
}

SPARTN_TO_RINEX = {
    "GPS": "G",
    "GAL": "E",
    "GLO": "R",
    "BEI": "C",
}

def decode_ocb(
        parsed,
        basedate=None,
):
    """
    Decode a SPARTN OCB message.

    The decoder extracts satellite-specific:

    - orbit corrections
    - clock corrections
    - code biases
    - phase biases

    and converts them into
    OCBSatelliteCorrection objects.

    Parameters
    ----------
    parsed : SPARTNMessage
        Parsed OCB message.
    basedate : datetime, optional
        Base date used to reconstruct
        16-bit SPARTN time tags.

    Returns
    -------
    list[OCBSatelliteCorrection]
        Decoded OCB satellite corrections.
    """
    identity = parsed.identity
    constellation = identity.split("-")[-1]

    gnss_time_tag = getattr(parsed, "gnssTimeTag")
    time_tag_type = getattr(parsed, "timeTagtype")

    if time_tag_type:
        epoch = timetag2date(gnss_time_tag)
    else:
        full_tag = convert_timetag(
            gnss_time_tag,
            basedate,
        )
        epoch = timetag2date(full_tag)

    sats = []

    idx = 1

    while hasattr(parsed, f"PRN_{idx:02d}"):

        prn = getattr(
            parsed,
            f"PRN_{idx:02d}"
        )

        sat_id = (
            f"{SPARTN_TO_RINEX[constellation]}"
            f"{prn:02d}"
        )

        bias_present = bool(
            getattr(parsed, f"SF014B_{idx:02d}", 0)
        )

        orbit_present = bool(
            getattr(parsed, f"SF014O_{idx:02d}", 0)
        )


        gps_iode = None
        glo_iode = None
        gal_iode = None
        bds_iode = None
        iode_continuity = None

        if orbit_present:
            gps_iode = getattr(
                parsed,
                f"SF018_{idx:02d}",
                None,
            )

            glo_iode = getattr(
                parsed,
                f"SF019_{idx:02d}",
                None,
            )

            gal_iode = getattr(
                parsed,
                f"SF099_{idx:02d}",
                None,
            )

            bds_iode = getattr(
                parsed,
                f"SF100_{idx:02d}",
                None,
            )

            iode_continuity = getattr(
                parsed,
                f"SF022_{idx:02d}",
                None,
            )

            radial_correction = getattr(
                parsed,
                f"SF020R_{idx:02d}",
                None,
            )
            along_correction = getattr(
                parsed,
                f"SF020A_{idx:02d}",
                None,
            )
            cross_correction = getattr(
                parsed,
                f"SF020C_{idx:02d}",
                None,
            )
        else:
            radial_correction = None
            along_correction = None
            cross_correction = None

        clock_present = bool(
            getattr(parsed, f"SF014C_{idx:02d}", 0)
        )

        if clock_present:
            clock_correction = getattr(
                parsed,
                f"SF020CK_{idx:02d}",
                None,
            )
            user_range_error_code = getattr(
                parsed,
                f"SF024_{idx:02d}",
                None,
            )

            user_range_error = URE_MAP.get(
                user_range_error_code,
                None,
            )

        else:
            clock_correction = None

        signal_biases = None

        if bias_present:

            signal_biases = []

            bidx = 1

            while (
                    hasattr(parsed, f"SF029_{idx:02d}_{bidx:02d}")
                    or hasattr(parsed, f"CodeBias_{idx:02d}_{bidx:02d}")
                    or hasattr(parsed, f"PhaseBias_{idx:02d}_{bidx:02d}")
            ):
                code_signal = getattr(
                    parsed,
                    f"CodeBias_{idx:02d}_{bidx:02d}",
                    None,
                )

                phase_signal = getattr(
                    parsed,
                    f"PhaseBias_{idx:02d}_{bidx:02d}",
                    None,
                )

                code_bias = getattr(
                    parsed,
                    f"SF029_{idx:02d}_{bidx:02d}",
                    None,
                )

                phase_bias = getattr(
                    parsed,
                    f"SF020PB_{idx:02d}_{bidx:02d}",
                    None,
                )

                continuity_indicator = getattr(
                    parsed,
                    f"SF015_{idx:02d}_{bidx:02d}",
                    None,
                )

                fix_indicator = getattr(
                    parsed,
                    f"SF023_{idx:02d}_{bidx:02d}",
                    None,
                )

                signal_biases.append(
                    SignalBias(
                        code_signal=code_signal,
                        phase_signal=phase_signal,
                        code_bias=code_bias,
                        phase_bias=phase_bias,
                        continuity_indicator=continuity_indicator,
                        fix_indicator=fix_indicator,
                    )
                )

                bidx += 1

        sat = OCBSatelliteCorrection(
            sat_id=sat_id,
            epoch=epoch,
            orbit_present=orbit_present,
            clock_present=clock_present,
            bias_present=bias_present,
            gps_iode=gps_iode,
            glo_iode=glo_iode,
            gal_iode=gal_iode,
            bds_iode=bds_iode,
            iode_continuity=iode_continuity,
            radial_correction=radial_correction,
            along_correction=along_correction,
            cross_correction=cross_correction,
            clock_correction=clock_correction,
            user_range_error=user_range_error,
            signal_biases=signal_biases,
        )
        sats.append(sat)

        idx += 1

    return sats