"""Read and count word sequences from the HW04 transcript archive."""

import json
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

SEQUENCE_KEY = "abstraction_layer_word_sequence"
ORDERS = range(1, 6)


def read_transcripts(archive_path: Path) -> Iterator[list[str]]:
    """Yield the whitespace-delimited tokens from each .jcor file."""
    with ZipFile(archive_path) as archive:
        records = [
            entry for entry in archive.infolist()
            if not entry.is_dir() and PurePosixPath(entry.filename).suffix == ".jcor"
        ]
        if not records:
            raise ValueError(f"{archive_path}: no .jcor files found")

        for record in records:
            try:
                document = json.loads(archive.read(record))
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                raise ValueError(f"{record.filename}: invalid JSON") from error

            if not isinstance(document, dict) or not isinstance(document.get(SEQUENCE_KEY), str):
                raise ValueError(f"{record.filename}: {SEQUENCE_KEY} must be a string")
            yield document[SEQUENCE_KEY].split()


def count_ngrams(transcripts: Iterable[list[str]]) -> dict[int, Counter[str]]:
    """Count overlapping windows separately within each transcript."""
    counts = {order: Counter() for order in ORDERS}
    for words in transcripts:
        for order, frequencies in counts.items():
            for start in range(len(words) - order + 1):
                phrase = " ".join(words[start:start + order])
                frequencies[phrase] += 1
    return counts


def top_ngrams(frequencies: Counter[str], limit: int = 100) -> list[tuple[str, int]]:
    """Rank by descending frequency, then by the original phrase text."""
    return sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))[:limit]
