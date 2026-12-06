from datetime import date
from pathlib import Path
from netrc import netrc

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
        f"COD0OPS{product}_"
        f"{year}{doy:03d}0000_"
        f"01D_05M_ORB.SP3.gz"
    )

def build_sp3_url(
    epoch: date,
    product: str = "RAP",
) -> str:
    """
    Build CDDIS URL for an SP3 product.
    """

    week, _ = datetime_to_gps_time(epoch)

    filename = build_sp3_filename(
        epoch=epoch,
        product=product,
    )

    return (
        f"https://cddis.nasa.gov/archive/gnss/products/"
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

    auth = netrc().authenticators("urs.earthdata.nasa.gov")

    if auth is None:
        raise RuntimeError(
            "Earthdata credentials not found in .netrc/_netrc"
        )

    username, _, password = auth

    logger.info("Downloading: %s", url)

    response = requests.get(
        url,
        auth=(username, password),
        stream=True,
        timeout=60,
    )

    response.raise_for_status()

    with open(output_file, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    return output_file