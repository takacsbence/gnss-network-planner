import logging
from datetime import datetime, timezone
from pathlib import Path

from src.precise.download_sp3_file import (
    download_igs_sp3,
)
from src.navigation.download_nav_file import decompress_gzip
from src.utils.logging_utils import setup_logging

def main():
    setup_logging()

    logger = logging.getLogger(__name__)

    project_root = Path(__file__).resolve().parent.parent

    output_dir = project_root / "data" / "sp3"

    compressed_sp3_file = download_igs_sp3(
        epoch=datetime(2026, 11, 19, tzinfo=timezone.utc,),
        output_dir=output_dir,
        product="RAP",
    )

    decompressed_sp3_file = decompress_gzip(compressed_sp3_file)

    logger.info(
        "sp3 file ready: %s",
        decompressed_sp3_file,
    )

if __name__ == "__main__":
    main()