from datetime import datetime
from pathlib import Path

from pyrtcm import RTCMReader

from src.corrections.models import RtcmMessage


def read_rtcm(
    filename: str | Path,
    gps_week_start: datetime,
) -> list[RtcmMessage]:

    """
    Read all RTCM messages from a file.
    """

    messages = []

    with open(filename, "rb") as stream:

        reader = RTCMReader(stream)

        for raw_data, parsed_data in reader:

            if parsed_data is None:
                continue

            msg = RtcmMessage(
                identity=parsed_data.identity,
                message=parsed_data,
                raw_data=raw_data,
                gps_week_start=gps_week_start,
            )

            messages.append(msg)

    return messages