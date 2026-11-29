from datetime import date
from pathlib import Path

from src.utils.time_utils import datetime_to_gps_time

import requests

import logging

logger = logging.getLogger(__name__)

def build_sp3_filename(
    epoch: date,
    product: str = "RAP",
) -> str:
    """
    Build SP3 filename.
    """

    year = epoch.year
    doy = epoch.timetuple().tm_yday

    return (
        f"IGS0OPS{product}_"
        f"{year}{doy:03d}0000_"
        f"01D_15M_ORB.SP3.gz"
    )

def build_sp3_url(
    epoch: date,
    product: str = "RAP",
) -> str:
    """
    Build BKG URL for an SP3 product.
    """

    week, _ = datetime_to_gps_time(epoch)

    filename = build_sp3_filename(
        epoch=epoch,
        product=product,
    )

    return (
        f"https://igs.bkg.bund.de/root_ftp/IGS/products/"
        f"{week}/{filename}"
    )

def download_igs_sp3(
    epoch: date,
    output_dir: Path,
    product: str = "RAP",
) -> Path:
    """Download an IGS SP3 file."""

    filename = build_sp3_filename(
        epoch=epoch,
        product=product,
    )

    output_file = output_dir / filename

    url = build_sp3_url(
        epoch=epoch,
        product=product,
    )

    logging.info(f"Downloading: {url}")

    logger.debug("Trying : %s", url)

    try:

        response = requests.get(
            url,
            stream=True,
            timeout=30,
        )

        response.raise_for_status()

        logger.debug("Download successful: %s", url)

        with open(output_file, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return output_file

    except requests.RequestException as exc:

        logger.debug(
            "Server unreachable: %s (%s)",
            url,
            exc,
        )

        last_exception = exc


    raise RuntimeError(
        f"Failed to download sp3 file. "
    ) from last_exception

    return output_file