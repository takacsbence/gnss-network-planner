from pathlib import Path
import logging

from src.utils.logging_utils import setup_logging
from src.corrections.loader import load_corrections

logger = logging.getLogger(__name__)

def main():
    setup_logging()

    PROJECT_ROOT = Path(__file__).resolve().parents[1]

    INPUT_FILE = PROJECT_ROOT / "data" / "corrections" / "20261010200418_.spartn"

    corr_db = load_corrections(INPUT_FILE)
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

    return corr_db

if __name__ == "__main__":

    corr_db = main()