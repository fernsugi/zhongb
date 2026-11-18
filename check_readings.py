"""Check the pinyin library's character readings against Unicode's.

zhongb gets its sounds from pypinyin. This compares pypinyin's first reading
of every character with the Unihan database and sorts the differences into:

  wrong      pypinyin's reading appears in none of Unihan's Mandarin fields
             (often a reading with the tone missing)
  different  both readings exist; the character has more than one, and the
             two sources disagree about which comes first

Get Unihan_Readings.txt from https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip

    python check_readings.py Unihan_Readings.txt           # report
    python check_readings.py Unihan_Readings.txt --write   # also rewrite
                                                           # character_readings.tsv

character_readings.tsv lists the readings of every "wrong" character, and of
the "different" ones named in PREFER_UNIHAN:
Unihan's first, then the other readings pypinyin has for it. morpher.py loads
it on top of pypinyin. Rebuild lexicon.tsv after changing it.
"""

import argparse
import collections
import os
import re

from pypinyin.constants import PINYIN_DICT
from pypinyin.contrib.tone_convert import to_normal, to_tone3

READINGS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "character_readings.tsv"
)
# Unihan fields that give Mandarin readings, most customary first
FIELDS = ("kMandarin", "kTGHZ2013", "kXHC1983", "kHanyuPinlu", "kHanyuPinyin")
# 通用规范汉字表, the 8,105 characters of standard modern Chinese
STANDARD_FIELD = "kTGHZ2013"
# "Different" characters where Unihan's first reading is the everyday one
# and pypinyin's is the rare one. Picked by hand.
PREFER_UNIHAN = set(
    "似谁匙仔伽傀哮脊椎澎框诘辗遛甸茸萎跄踉谩摒拽杠肋聒剌嗲哇嗦掺孱珩芎菟豉沤擘"
)

# Characters where both sources put a rare reading first. Picked by hand.
HAND_PICKED = {"佛": "fó"}


def load_unihan(path):
    """codepoint -> {field: value}"""
    unihan = collections.defaultdict(dict)
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("U+"):
                codepoint, field, value = line.rstrip("\n").split("\t")
                unihan[int(codepoint[2:], 16)][field] = value
    return unihan


def unihan_readings(entry):
    """Every Mandarin reading Unihan gives for a character."""
    readings = []
    for field in FIELDS:
        # Drop dictionary positions such as "10019.020:" and counts "(32)"
        value = re.sub(r"[0-9.,*]+:|\([0-9]+\)", " ", entry.get(field, ""))
        readings += [r for r in re.split(r"[ ,]+", value) if r]
    return readings


def compare(unihan):
    """Yield (character, pypinyin reading, Unihan reading, verdict, standard)."""
    for codepoint, readings in PINYIN_DICT.items():
        entry = unihan.get(codepoint, {})
        if "kMandarin" not in entry:
            continue
        ours = readings.split(",")[0]
        theirs = entry["kMandarin"].split()[0]
        if ours == theirs:
            verdict = "same"
        elif ours in unihan_readings(entry):
            verdict = "different"
        else:
            verdict = "wrong"
        yield chr(codepoint), ours, theirs, verdict, STANDARD_FIELD in entry


def has_tone(reading):
    return not to_tone3(reading, neutral_tone_with_five=True).endswith("5")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("unihan", help="Path to Unihan_Readings.txt")
    parser.add_argument(
        "--write", action="store_true", help="Rewrite character_readings.tsv"
    )
    args = parser.parse_args()

    rows = list(compare(load_unihan(args.unihan)))
    for name, chosen in [
        ("Standard characters", [r for r in rows if r[4]]),
        ("All characters", rows),
    ]:
        counts = collections.Counter(r[3] for r in chosen)
        print(f"{name}: {len(chosen)}")
        for verdict in ("same", "different", "wrong"):
            print(f"  {verdict:<10} {counts[verdict]}")
    for verdict in ("wrong", "different"):
        print(f"\n{verdict} (character  pypinyin  Unihan), standard characters:")
        for character, ours, theirs, v, standard in rows:
            if v == verdict and standard:
                print(f"  {character}  {ours}  {theirs}")

    if args.write:
        # Unihan has a few non-Mandarin entries ("tunwa"); keep real syllables
        syllables = {
            to_normal(reading)
            for readings in PINYIN_DICT.values()
            for reading in readings.split(",")
        }
        with open(READINGS_PATH, "w", encoding="utf-8") as f:
            for character, _, theirs, verdict, _ in rows:
                corrected = verdict == "wrong" or (
                    verdict == "different" and character in PREFER_UNIHAN
                )
                if character in HAND_PICKED:
                    theirs, corrected = HAND_PICKED[character], True
                if corrected and to_normal(theirs) in syllables:
                    # A character can have several readings: keep the others,
                    # except ones that only lack a tone mark
                    others = [
                        reading
                        for reading in PINYIN_DICT[ord(character)].split(",")
                        if reading != theirs and has_tone(reading)
                    ]
                    f.write(f"{character}\t{','.join([theirs] + others)}\n")


if __name__ == "__main__":
    main()
