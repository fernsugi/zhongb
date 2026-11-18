"""Character ranks: the part of standard zhongb that keeps it reversible.

Characters with the same sound are spelled the same. Standard zhongb tells
them apart with a silent suffix made of tone letters, written right after the
syllable's own tone letter. The most common character of each sound is
written plainly; the others follow in order of how common they are:

    sheuq 是    sheuqb 事    sheuqd 市    sheuqj 式

Tone letters never spell a sound, so the first one after a syllable is its
tone and any that follow are the suffix.

lexicon.tsv holds the frozen order: one line per syllable, characters in rank
order. Rebuild it from scratch with:  python lexicon.py build --force
"""

import argparse
import collections
import os
import re

from const import HAN, SOUND_LETTERS, TONES

HERE = os.path.dirname(os.path.abspath(__file__))
LEXICON_PATH = os.path.join(HERE, "lexicon.tsv")
OVERRIDES_PATH = os.path.join(HERE, "lexicon_overrides.tsv")

HAN_RE = re.compile(rf"^[{HAN}]+$")
# One written syllable: sound letters, tone letter, rank suffix
SYLLABLE_RE = re.compile(rf"([{SOUND_LETTERS}]+[{TONES}])([{TONES}]*)")
WORD_RE = re.compile(rf"(?:[{SOUND_LETTERS}]+[{TONES}]+)+")


# --- suffix <-> rank ---------------------------------------------------------


def rank_to_suffix(rank):
    """0 -> "", 1..5 -> b d j q v, 6 -> bb, 7 -> bd ... (no zero digit)."""
    suffix = ""
    while rank > 0:
        rank, digit = divmod(rank - 1, len(TONES))
        suffix = TONES[digit] + suffix
    return suffix


def suffix_to_rank(suffix):
    rank = 0
    for letter in suffix:
        rank = rank * len(TONES) + TONES.index(letter) + 1
    return rank


def split_word(zhongb_word):
    """"thabbmernv" -> [("thab", 1), ("mernv", 0)]. None if not standard zhongb."""
    if not WORD_RE.fullmatch(zhongb_word):
        return None
    return [
        (syllable, suffix_to_rank(suffix))
        for syllable, suffix in SYLLABLE_RE.findall(zhongb_word)
    ]


# --- reading the lexicon -----------------------------------------------------


def load_groups(path=LEXICON_PATH):
    """syllable -> its characters in rank order."""
    groups = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            syllable, characters = line.rstrip("\n").split("\t")
            groups[syllable] = characters
    return groups


def load_ranks(path=LEXICON_PATH):
    """(character, syllable) -> rank."""
    return {
        (character, syllable): rank
        for syllable, characters in load_groups(path).items()
        for rank, character in enumerate(characters)
    }


# --- building it -------------------------------------------------------------


def dictionary_words():
    """(word, frequency) for every Chinese word in jieba's dictionary."""
    import jieba

    path = os.path.join(os.path.dirname(jieba.__file__), "dict.txt")
    with open(path, encoding="utf-8") as f:
        for line in f:
            word, frequency = line.split()[:2]
            if HAN_RE.match(word):
                yield word, int(frequency)


def count_readings():
    """syllable -> {character: how often it is read that way}.

    Counts come from running every dictionary word through the converter, so
    a character is counted under the reading it really has in each word.
    Every other reading pypinyin knows is added with a count of zero.
    """
    from pypinyin.constants import PINYIN_DICT
    from pypinyin.contrib.tone_convert import to_tone3

    # morpher imports this module, so it can only be imported here
    from morpher import chinese_to_pinyin, morph_syllable

    counts = collections.defaultdict(collections.Counter)
    for word, frequency in dictionary_words():
        readings = chinese_to_pinyin(word)
        if len(readings) == len(word):
            for character, reading in zip(word, readings):
                syllable = morph_syllable(reading)
                # Skip the few characters pypinyin has no reading for
                if syllable:
                    counts[syllable][character] += frequency
    for codepoint, readings in PINYIN_DICT.items():
        for reading in readings.split(","):
            syllable = morph_syllable(
                to_tone3(reading, v_to_u=False, neutral_tone_with_five=True)
            )
            if syllable:
                counts[syllable][chr(codepoint)] += 0
    return counts


def load_overrides(path=OVERRIDES_PATH):
    """syllable -> characters that must come first, in this order."""
    overrides = {}
    if not os.path.exists(path):
        return overrides
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line:
                syllable, characters = line.split("\t")
                overrides[syllable] = characters.replace(" ", "")
    return overrides


def build(path=LEXICON_PATH):
    counts = count_readings()
    overrides = load_overrides()
    with open(path, "w", encoding="utf-8") as f:
        for syllable in sorted(set(counts) | set(overrides)):
            first = overrides.get(syllable, "")
            # Most frequent first; the character itself breaks ties
            rest = sorted(
                (c for c in counts.get(syllable, {}) if c not in first),
                key=lambda c: (-counts[syllable][c], c),
            )
            f.write(f"{syllable}\t{first}{''.join(rest)}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Character rank list for zhongb.")
    parser.add_argument("command", choices=["build"])
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite lexicon.tsv. This can change existing spellings.",
    )
    args = parser.parse_args()
    if os.path.exists(LEXICON_PATH) and not args.force:
        parser.error("lexicon.tsv already exists; pass --force to rebuild it")
    build()
