import os
from pathlib import Path
from datetime import datetime

from pyspartn import timetag2date

from src.io.spartn_reader import read_spartn
from src.corrections.ocb_decoder import decode_ocb
from src.corrections.database import CorrectionDatabase
from src.corrections.hpac_decoder import decode_hpac
from src.corrections.gad_decoder import decode_gad



def load_corrections(
        input_file: Path,
) -> CorrectionDatabase:
    """
    Load SPARTN corrections into a correction database.

    The function reads all messages from the SPARTN
    log file and decodes:

    - OCB orbit, clock and bias corrections
    - HPAC atmospheric corrections
    - GAD area definitions

    Parameters
    ----------
    input_file : Path
        SPARTN log file.

    Returns
    -------
    CorrectionDatabase
        Database containing all decoded correction
        information.
    """

    db = CorrectionDatabase()

    # első teljes time tag-ből meghatározott referenciadátum
    date0 = None

    ocb_message_count = 0
    ocb_satellite_count = 0
    gad_message_count = 0

    hpac_message_count = 0
    hpac_area_count = 0
    gad_area_count = 0

    for msg in read_spartn(input_file):

        parsed = msg.message

        if date0 is None:

            time_tag_type = getattr(
                parsed,
                "timeTagtype",
                None,
            )

            if time_tag_type:

                gnss_time_tag = getattr(
                    parsed,
                    "gnssTimeTag",
                )

                date0 = timetag2date(
                    gnss_time_tag
                )

        if msg.is_ocb:

            sats = decode_ocb(
                msg.message,
                basedate=date0,
            )

            db.add_ocb_list(sats)

            ocb_message_count += 1
            ocb_satellite_count += len(sats)

        elif msg.is_hpac:

            areas = decode_hpac(
                msg.message,
                basedate=date0,
            )

            db.add_hpac_list(areas)

            hpac_message_count += 1
            hpac_area_count += len(areas)

        elif msg.is_gad:
            areas = decode_gad(
                msg.message,
                basedate=date0,
            )

            db.add_gad_list(areas)

            gad_message_count += 1
            gad_area_count += len(areas)

    return db
