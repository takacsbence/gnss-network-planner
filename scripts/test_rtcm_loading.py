from pathlib import Path
from datetime import datetime, timezone
import logging

from collections import Counter

from src.io.rtcm_reader import read_rtcm
from src.utils.time_utils import gps_week_start

from src.utils.logging_utils import setup_logging
from src.corrections.loader_rtcm import load_rtcm_corrections

logger = logging.getLogger(__name__)


def main():
    setup_logging()

    PROJECT_ROOT = Path(__file__).resolve().parent.parent

    filename = (
        PROJECT_ROOT
        / "data"
        / "corrections"
        / "SSRA00BKG02414414.rtcm3"
    )

    approximate_date = datetime(
        2024,
        5,
        23,
        tzinfo=timezone.utc,
    )

    week_start = gps_week_start(approximate_date)

    messages = read_rtcm(
        filename,
        gps_week_start=week_start,
    )

    message_types = Counter(
        msg.identity
        for msg in messages
    )

    logger.info("RTCM message statistics:")

    for msg_type, count in sorted(message_types.items()):
        logger.info(
            "  RTCM %s : %d messages",
            msg_type,
            count,
        )

    corr_db = load_rtcm_corrections(
        input_file=filename,
        approximate_date=approximate_date,
    )

    stats = corr_db.statistics()

    logger.info(
        "Loaded RTCM corrections: "
        "OCB=%d records (%d satellites)",
        stats["ocb_records"],
        stats["ocb_satellites"],
    )

    epoch = datetime(
        2024,
        5,
        23,
        14,
        15,
        2,
        tzinfo=timezone.utc,
    )

    corr = corr_db.get_ocb(
        sat_id="G02",
        epoch=epoch,
    )

    logger.info("%s", corr)

    return corr_db



if __name__ == "__main__":
    corr_db = main()