"""Check the pinyin library's word readings against the CC-CEDICT dictionary.

pypinyin reads a word it does not know one character at a time, which goes
wrong for characters with several readings (全长 as "quan zhang"). This looks
up every word of jieba's dictionary in CC-CEDICT and writes the readings that
disagree to word_readings.tsv, which morpher.py puts ahead of pypinyin.

Left alone: words where the two only differ in neutral tones or in the tone
of 一 / 不, and CC-CEDICT's "r" spelling of 儿.

Get the dictionary from https://www.mdbg.net/chinese/dictionary?page=cc-cedict

    python check_words.py cedict_ts.u8            # report
    python check_words.py cedict_ts.u8 --write    # also rewrite word_readings.tsv

Rebuild lexicon.tsv after changing word_readings.tsv.
"""

import argparse
import collections
import re

from lexicon import HAN_RE, dictionary_words
from morpher import WORD_READINGS_PATH, library_pinyin, morph_syllable

ENTRY_RE = re.compile(r"^\S+ (\S+) \[([^\]]+)\] /")
SYLLABLE_RE = re.compile(r"[a-z]+[1-5]")
TONE_SHIFTING = "一不"
# Words where pypinyin has the standard reading and CC-CEDICT a variant
KEEP_PYPINYIN = {"下载", "上载", "半生不熟", "行商", "懒洋洋", "穿着"}

HEADER = """\
# Word readings that correct pypinyin, written by check_words.py.
# Derived from CC-CEDICT (https://cc-cedict.org), which is licensed
# CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).
"""


def load_cedict(path):
    """word (simplified) -> list of readings, each a list of syllables."""
    readings = collections.defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for line in f:
            match = ENTRY_RE.match(line)
            if not match or not HAN_RE.match(match.group(1)):
                continue
            word = match.group(1)
            reading = match.group(2).lower().replace("u:", "v").split()
            if len(reading) == len(word) and all(
                SYLLABLE_RE.fullmatch(s) and morph_syllable(s) for s in reading
            ):
                readings[word].append(reading)
    return readings


def only_tone_convention(word, ours, theirs):
    """True if the readings differ just in neutral tones or 一 / 不."""
    return all(
        a == b
        or (a[:-1] == b[:-1] and (c in TONE_SHIFTING or "5" in (a[-1], b[-1])))
        for a, b, c in zip(ours, theirs, word)
    )


def compare(cedict):
    """Yield (word, frequency, pypinyin reading, CC-CEDICT reading) to fix."""
    for word, frequency in dictionary_words():
        theirs = cedict.get(word)
        if len(word) < 2 or not theirs or word in KEEP_PYPINYIN:
            continue
        ours = library_pinyin(word)
        if len(ours) != len(word):
            continue
        if any(only_tone_convention(word, ours, reading) for reading in theirs):
            continue
        yield word, frequency, ours, theirs[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("cedict", help="Path to the CC-CEDICT file")
    parser.add_argument(
        "--write", action="store_true", help="Rewrite word_readings.tsv"
    )
    args = parser.parse_args()

    rows = sorted(compare(load_cedict(args.cedict)), key=lambda r: (-r[1], r[0]))
    print(f"{len(rows)} words read differently (word  pypinyin  CC-CEDICT):")
    for word, _, ours, theirs in rows:
        print(f"  {word}  {' '.join(ours)}  {' '.join(theirs)}")

    if args.write:
        with open(WORD_READINGS_PATH, "w", encoding="utf-8") as f:
            f.write(HEADER)
            for word, _, _, theirs in sorted(rows):
                f.write(f"{word}\t{' '.join(theirs)}\n")


if __name__ == "__main__":
    main()
