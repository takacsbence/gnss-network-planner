from src.corrections.models import GADArea

from pyspartn.spartnhelpers import (
    timetag2date,
    convert_timetag,
)

def decode_gad(parsed, basedate=None):
    def decode_gad(parsed, basedate=None):
        """
        Decode a SPARTN GAD message.

        The decoder extracts all GAD areas contained in the
        message and converts their grid definitions into
        GADArea objects.

        Parameters
        ----------
        parsed : SPARTNMessage
            Parsed GAD message.
        basedate : datetime, optional
            Base date used to reconstruct 16-bit SPARTN
            time tags.

        Returns
        -------
        list[GADArea]
            List of decoded GAD areas.
        """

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

    area_count=getattr(
                parsed,
                "SF030"
            )

    for area_idx in range(1, area_count + 1):

        area = GADArea(
            epoch=epoch,

            area_id=getattr(
                parsed,
                f"SF031_{area_idx:02d}"
            ),

            ref_latitude=getattr(
                parsed,
                f"SF032_{area_idx:02d}"
            ),

            ref_longitude=getattr(
                parsed,
                f"SF033_{area_idx:02d}"
            ),

            lat_node_count=getattr(
                parsed,
                f"SF034_{area_idx:02d}"
            ),

            lon_node_count=getattr(
                parsed,
                f"SF035_{area_idx:02d}"
            ),

            lat_spacing_deg=getattr(
                parsed,
                f"SF036_{area_idx:02d}"
            ),

            lon_spacing_deg=getattr(
                parsed,
                f"SF037_{area_idx:02d}"
            ),
        )

        areas.append(area)

    return areas
