from pathlib import Path
from datetime import datetime, timezone
import logging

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
        0,
        0,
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