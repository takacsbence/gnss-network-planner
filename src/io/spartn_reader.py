from pathlib import Path
from pyspartn import SPARTNReader
from src.corrections.models import SpartnMessage


def read_spartn(filename: str | Path) -> list:
    """
    Beolvassa az összes SPARTN üzenetet egy fájlból.
    """

    messages = []

    with open(filename, "rb") as stream:

        reader = SPARTNReader(stream, decode=True)

        for raw_data, parsed_data in reader:

            if parsed_data is None:
                continue

            msg = SpartnMessage(
                identity=parsed_data.identity,
                message=parsed_data,
                raw_data=raw_data,
            )


            messages.append(msg)

    return messages