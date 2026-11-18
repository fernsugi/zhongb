"""Homophone ranks: tells apart words that sound (and so are spelled) the same.

Words with the same xhong spelling are ordered by how common they are. The
most common one is written plainly; the others get a silent suffix made of
tone letters after the last tone letter:

    thab 他    thabb 她    thabd 它

lexicon.tsv holds the frozen order for every spelling shared by two or more
words. Rebuild it from scratch with:  python lexicon.py build --force
"""

import argparse
import collections
import os
import re

from const import TONES

HERE = os.path.dirname(os.path.abspath(__file__))
LEXICON_PATH = os.path.join(HERE, "lexicon.tsv")
OVERRIDES_PATH = os.path.join(HERE, "lexicon_overrides.tsv")
CACHE_PATH = os.path.join(HERE, ".xhong_reverse_cache.tsv")

HAN_RE = re.compile(r"^[一-鿿]+$")
# The last syllable's tone letter, then the rank suffix
WORD_RE = re.compile(rf"^([a-z]*?[{TONES}])([{TONES}]*)$")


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


def split_suffix(xhong_word):
    """"thabd" -> ("thab", 2). None if it is not a toned xhong word."""
    match = WORD_RE.match(xhong_word)
    if not match:
        return None
    return match.group(1), suffix_to_rank(match.group(2))


# --- reading the lexicon -----------------------------------------------------


def load_groups(path=LEXICON_PATH):
    """spelling -> words in rank order."""
    groups = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            spelling, words = line.rstrip("\n").split("\t")
            groups[spelling] = words.split(" ")
    return groups


def load_ranks(path=LEXICON_PATH):
    """(word, spelling) -> rank, for every word that shares its spelling."""
    return {
        (word, spelling): rank
        for spelling, words in load_groups(path).items()
        for rank, word in enumerate(words)
    }


# --- building it -------------------------------------------------------------


def spell_word(word):
    """Chinese word -> xhong with every tone written."""
    from morpher import chinese_to_pinyin, morph_word

    return "".join(morph_word(p) for p in chinese_to_pinyin(word))


def dictionary_words():
    """(word, frequency) for every Chinese word in jieba's dictionary."""
    import jieba

    path = os.path.join(os.path.dirname(jieba.__file__), "dict.txt")
    with open(path, encoding="utf-8") as f:
        for line in f:
            word, frequency = line.split()[:2]
            if HAN_RE.match(word):
                yield word, int(frequency)


def spell_dictionary():
    """spelling -> [(frequency, word), ...] for the whole dictionary."""
    by_spelling = collections.defaultdict(list)
    for word, frequency in dictionary_words():
        by_spelling[spell_word(word)].append((frequency, word))
    return by_spelling


def load_overrides(path=OVERRIDES_PATH):
    """spelling -> words that must come first, in this order."""
    overrides = {}
    if not os.path.exists(path):
        return overrides
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line:
                spelling, words = line.split("\t")
                overrides[spelling] = words.split(" ")
    return overrides


def build(path=LEXICON_PATH):
    by_spelling = spell_dictionary()
    overrides = load_overrides()
    with open(path, "w", encoding="utf-8") as f:
        for spelling in sorted(set(by_spelling) | set(overrides)):
            first = overrides.get(spelling, [])
            # Most frequent first; the word itself breaks ties
            rest = [
                word
                for _, word in sorted(
                    by_spelling.get(spelling, []), key=lambda e: (-e[0], e[1])
                )
                if word not in first
            ]
            words = first + rest
            if len(words) > 1:
                f.write(f"{spelling}\t{' '.join(words)}\n")
    return by_spelling


# --- xhong -> Chinese --------------------------------------------------------


def load_unique_words():
    """spelling -> word for dictionary words whose spelling nobody shares.

    Spelling the whole dictionary takes a while, so the result is cached.
    """
    if not os.path.exists(CACHE_PATH):
        shared = load_groups()
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            for spelling, entries in spell_dictionary().items():
                if spelling not in shared and len(entries) == 1:
                    f.write(f"{spelling}\t{entries[0][1]}\n")
    with open(CACHE_PATH, encoding="utf-8") as f:
        return dict(line.rstrip("\n").split("\t") for line in f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Homophone rank list for xhong.")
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
    if os.path.exists(CACHE_PATH):
        os.remove(CACHE_PATH)
