from src.corrections.models import (
    HPACArea,
    HPACSatelliteCorrection,
)
from pyspartn.spartnhelpers import (
    timetag2date,
    convert_timetag,
)

TROPO_QUAL_SIGMA_M = {
    0: None,
    1: 0.010,
    2: 0.020,
    3: 0.040,
    4: 0.080,
    5: 0.160,
    6: 0.320,
    7: None,      # > 0.320 m
}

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

SPARTN_TO_RINEX = {
    "GPS": "G",
    "GAL": "E",
    "GLO": "R",
    "BEI": "C",
}

def decode_hpac(parsed, basedate=None):
    """
    Decode a SPARTN HPAC message.

    The decoder extracts:

    - HPAC area metadata
    - tropospheric model parameters
    - ionospheric model parameters
    - satellite-specific ionospheric coefficients

    Both small and large coefficient blocks are
    supported for tropospheric and ionospheric
    corrections.

    Parameters
    ----------
    parsed : SPARTNMessage
        Parsed HPAC message.
    basedate : datetime, optional
        Base date used for 16-bit time tag conversion.

    Returns
    -------
    list[HPACArea]
        Decoded HPAC areas.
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

    areas = []

    area_idx = 1

    while hasattr(parsed, f"SF031_{area_idx:02d}"):
        tropo_model_size = getattr(
            parsed,
            f"SF044_{area_idx:02d}",
            None,
        )

        if tropo_model_size == 0:
            T00 = getattr(
                parsed,
                f"SF045_{area_idx:02d}",
                None,
            )
            T01 = getattr(
                parsed,
                f"SF046a_{area_idx:02d}",
                None,
            )
            T10 = getattr(
                parsed,
                f"SF046b_{area_idx:02d}",
                None,
            )
            T11 = getattr(
                parsed,
                f"SF047_{area_idx:02d}",
                None,
            )


        elif tropo_model_size == 1:
            T00 = getattr(
                parsed,
                f"SF048_{area_idx:02d}",
                None,
            )
            T01 = getattr(
                parsed,
                f"SF049a_{area_idx:02d}",
                None,
            )
            T10 = getattr(
                parsed,
                f"SF049b_{area_idx:02d}",
                None,
            )
            T11 = getattr(
                parsed,
                f"SF050_{area_idx:02d}",
                None,
            )

        tropo_qual = getattr(
            parsed,
            f"SF042_{area_idx:02d}",
            None,
        )

        tropo_sigma_m = TROPO_QUAL_SIGMA_M.get(
            tropo_qual
        )

        area = HPACArea(
            epoch=epoch,
            area_index=area_idx,

            area_id=getattr(
                parsed,
                f"SF031_{area_idx:02d}",
                None
            ),

            tropo_block_present=getattr(
                parsed,
                f"SF040T_{area_idx:02d}",
                None
            ),

            iono_block_present=getattr(
                parsed,
                f"SF040I_{area_idx:02d}",
                None
            ),

            tropo_eq_type=getattr(
                parsed,
                f"SF041_{area_idx:02d}",
                None
            ),

            tropo_qual=tropo_qual,
            tropo_sigma_m=tropo_sigma_m,

            iono_eq_type=getattr(
                parsed,
                f"SF054_{area_idx:02d}",
                None,
            ),
            average_vert_hydro_delay=getattr(parsed, f"SF043_{area_idx:02d}", None),
            T00=T00,
            T01=T01,
            T10=T10,
            T11=T11,

        )

        sat_idx = 1

        while hasattr(parsed, f"PRN_{area_idx:02d}_{sat_idx:02d}"):
            prn = getattr(
                parsed,
                f"PRN_{area_idx:02d}_{sat_idx:02d}",
            )

            sat_id = (
                f"{SPARTN_TO_RINEX[constellation]}"
                f"{prn:02d}"
            )

            iono_qual = getattr(
                parsed,
                f"SF055_{area_idx:02d}_{sat_idx:02d}",
                None,
            )

            iono_sigma_tecu = (
                IONO_QUAL_TECU.get(
                    iono_qual
                )
            )

            iono_model_size = getattr(
                parsed,
                f"SF056_{area_idx:02d}_{sat_idx:02d}",
                None,
            )

            if iono_model_size == 0:
                C00 = getattr(
                    parsed,
                    f"SF057_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )
                C01=getattr(
                    parsed,
                    f"SF058a_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )
                C10=getattr(
                    parsed,
                    f"SF058b_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )
                C11=getattr(
                    parsed,
                    f"SF059_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )


            elif iono_model_size == 1:
                C00 = getattr(
                    parsed,
                    f"SF060_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )
                C01=getattr(
                    parsed,
                    f"SF061a_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )
                C10=getattr(
                    parsed,
                    f"SF061b_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )
                C11=getattr(
                    parsed,
                    f"SF062_{area_idx:02d}_{sat_idx:02d}",
                    None,
                )

            sat = HPACSatelliteCorrection(
                sat_id=sat_id,
                iono_qual=iono_qual,
                iono_sigma_tecu=iono_sigma_tecu,
                iono_model_size=iono_model_size,
                C00=C00,
                C01=C01,
                C10=C10,
                C11=C11,
            )

            area.satellites.append(sat)

            sat_idx += 1

        areas.append(area)

        area_idx += 1

    return areas