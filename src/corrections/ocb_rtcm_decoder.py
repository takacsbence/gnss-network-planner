from datetime import timedelta

from src.corrections.models import OCBSatelliteCorrection


def decode_rtcm_1060(
    msg,
) -> list[OCBSatelliteCorrection]:
    """
    Decode RTCM 1060 GPS combined orbit and clock corrections.
    """

    corrections = []

    rtcm = msg.message

    epoch = msg.epoch

    for idx in range(1, rtcm.DF387 + 1):

        prn = getattr(rtcm, f"DF068_{idx:02d}")

        correction = OCBSatelliteCorrection(
            sat_id=f"G{prn:02d}",
            epoch=epoch,
            orbit_present=True,
            clock_present=True,
            bias_present=False,
            gps_iode=getattr(rtcm, f"DF071_{idx:02d}"),
            radial_correction=getattr(rtcm, f"DF365_{idx:02d}") / 1000.0,
            along_correction=getattr(rtcm, f"DF366_{idx:02d}") / 1000.0,
            cross_correction=getattr(rtcm, f"DF367_{idx:02d}") / 1000.0,
            clock_correction=getattr(rtcm, f"DF376_{idx:02d}") / 1000.0,
            clock_rate=getattr(rtcm, f"DF377_{idx:02d}") / 1000.0,
            clock_rate_rate=getattr(rtcm, f"DF378_{idx:02d}") / 1000.0,
        )

        corrections.append(correction)

    return corrections