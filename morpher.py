"""Chinese -> zhongb."""

import argparse
import dataclasses
import functools
import os
import re

import jieba.posseg
from pypinyin import Style, load_single_dict, pinyin
from pypinyin.constants import PHRASES_DICT, PINYIN_DICT
from pypinyin.contrib.tone_convert import to_tone3

from const import (
    BUZZ,
    CLOSING_MARKS,
    FINAL_SPELLING,
    HAN,
    INITIAL_SPELLING,
    OPENING_MARKS,
    PALATAL_OF,
    PUNCTUATION,
    READING_OVERRIDES,
    SYLLABIC,
    TONES,
    ZERO_INITIAL_SPELLING,
    ZHE_PARTICLE,
)
from lexicon import load_ranks, rank_to_suffix

HERE = os.path.dirname(os.path.abspath(__file__))
# Corrections to pypinyin, see check_readings.py and check_words.py
CHARACTER_READINGS_PATH = os.path.join(HERE, "character_readings.tsv")
WORD_READINGS_PATH = os.path.join(HERE, "word_readings.tsv")


def load_tsv(path):
    """Two-column file -> dict. Lines starting with # are comments."""
    with open(path, encoding="utf-8") as f:
        return dict(
            line.rstrip("\n").split("\t") for line in f if not line.startswith("#")
        )


load_single_dict({ord(c): r for c, r in load_tsv(CHARACTER_READINGS_PATH).items()})


@dataclasses.dataclass(frozen=True)
class Options:
    """Which parts of a syllable get written. The default is standard zhongb."""

    tone: bool = True  # tone letters
    neutral: bool = True  # the neutral tone letter
    buzz: bool = True  # the buzzing vowel "eu"
    rank: bool = True  # the suffix that tells same-sounding characters apart
    short_er: bool = False  # simplify "er" to "r"

    @property
    def full_tones(self):
        return self.tone and self.neutral

    @property
    def ranked(self):
        # The suffix needs the full spelling in front of it
        return self.rank and self.full_tones and self.buzz and not self.short_er


STANDARD = Options()


# --- pinyin -> sound -------------------------------------------------------

PINYIN_RE = re.compile(r"^([a-zêü]+)([1-5])$")
BUZZ_INITIALS = ("zh", "ch", "sh", "r", "z", "c", "s")
# Longest first so "zh" wins over "z"
INITIALS_BY_LENGTH = sorted(INITIAL_SPELLING, key=len, reverse=True)
FULL_FINALS = {"iu": "iou", "ui": "uei", "un": "uen"}


def pinyin_to_sound(syllable):
    """Toneless pinyin -> (initial, final) in the canonical form of const.py."""
    s = syllable.replace("v", "ü")
    if s in SYLLABIC:
        return ("", s)

    if s[0] == "y":
        if s.startswith("yu"):
            return ("", "ü" + s[2:])
        final = s[1:] if s[1:].startswith("i") else "i" + s[1:]
        return ("", FULL_FINALS.get(final, final))
    if s[0] == "w":
        return ("", "u" if s == "wu" else "u" + s[1:])

    initial = next((i for i in INITIALS_BY_LENGTH if s.startswith(i)), "")
    final = s[len(initial) :]
    if not initial:
        return ("", final)

    if initial in "jqx" and final.startswith("u"):
        final = "ü" + final[1:]
    elif initial in "nl" and final == "ue":
        final = "üe"
    elif initial in BUZZ_INITIALS and final == "i":
        final = BUZZ
    elif initial in "bpmf" and final == "o":
        final = "uo"
    return (initial, FULL_FINALS.get(final, final))


# --- sound -> zhongb --------------------------------------------------------


def spell_sound(initial, final, buzz=True, short_er=False):
    """(initial, final) -> toneless zhongb spelling. KeyError if unknown."""
    if not initial:
        body = final if final in SYLLABIC else ZERO_INITIAL_SPELLING[final]
    elif final == BUZZ and not buzz:
        body = INITIAL_SPELLING[initial]
    else:
        body = INITIAL_SPELLING[initial] + FINAL_SPELLING[final]
    return body.replace("er", "r") if short_er else body


def spell_tone(tone, options=STANDARD):
    if not options.tone or (tone == "5" and not options.neutral):
        return ""
    return TONES[int(tone) - 1]


def morph_syllable(syllable, options=STANDARD):
    """Pinyin syllable with tone digit ("zhong1") -> zhongb ("zhongb").

    Returns None for anything that is not a pinyin syllable. The rank suffix
    belongs to a character, not a sound, and is added in morph_word.
    """
    match = PINYIN_RE.match(syllable)
    if not match:
        return None
    try:
        body = spell_sound(
            *pinyin_to_sound(match.group(1)),
            buzz=options.buzz,
            short_er=options.short_er,
        )
    except KeyError:
        return None
    return body + spell_tone(match.group(2), options)


# --- zhongb -> sound (the reading direction, used to check the rule) --------

# z / c / s each spell two initials; read_syllable picks by the next letter
_SPELLING_TO_INITIAL = {
    spelling: sound
    for sound, spelling in INITIAL_SPELLING.items()
    if sound not in PALATAL_OF.values()
}
_SPELLING_TO_FINAL = {v: k for k, v in FINAL_SPELLING.items()}
_SPELLING_TO_ZERO_FINAL = {v: k for k, v in ZERO_INITIAL_SPELLING.items()}
_INITIAL_SPELLINGS_BY_LENGTH = sorted(_SPELLING_TO_INITIAL, key=len, reverse=True)


def read_syllable(zhongb):
    """Toned zhongb syllable -> (initial, final, tone digit), using only the table.

    Returns None if the spelling is not a valid syllable.
    """
    if len(zhongb) < 2 or zhongb[-1] not in TONES:
        return None
    body, tone = zhongb[:-1], str(TONES.index(zhongb[-1]) + 1)
    if body in SYLLABIC:
        return ("", body, tone)
    if body in _SPELLING_TO_ZERO_FINAL:
        return ("", _SPELLING_TO_ZERO_FINAL[body], tone)
    for spelling in _INITIAL_SPELLINGS_BY_LENGTH:
        rest = body[len(spelling) :]
        if body.startswith(spelling) and rest in _SPELLING_TO_FINAL:
            initial = _SPELLING_TO_INITIAL[spelling]
            if initial in PALATAL_OF and rest[0] in "iy":
                initial = PALATAL_OF[initial]
            return (initial, _SPELLING_TO_FINAL[rest], tone)
    return None


# --- joining syllables into a word -----------------------------------------


@functools.lru_cache(maxsize=None)
def all_spellings(options=STANDARD):
    """Every syllable-with-tone that exists, spelled under the given options."""
    spellings = set()
    for readings in PINYIN_DICT.values():
        for reading in readings.split(","):
            syllable = to_tone3(reading, v_to_u=False, neutral_tone_with_five=True)
            # Bare-consonant interjections always stand alone, see join_syllables
            if syllable[:-1] in SYLLABIC:
                continue
            spelled = morph_syllable(syllable, options)
            if spelled:
                spellings.add(spelled)
    return frozenset(spellings)


def count_readings(text, units):
    """In how many ways `text` splits into syllables from `units`."""
    longest = max(map(len, units))

    @functools.lru_cache(maxsize=None)
    def count(start):
        if start == len(text):
            return 1
        return sum(
            count(end)
            for end in range(start + 1, min(len(text), start + longest) + 1)
            if text[start:end] in units
        )

    return count(0)


def join_syllables(syllables, options=STANDARD):
    """Join the syllables of one word.

    With every tone written the syllables simply run together. When tones are
    left out, a space is put wherever the joined letters could be read as
    different syllables, so one spelling still gives one sound: a run of
    letters that is a whole syllable is that syllable, and any other run
    splits in exactly one way. The bare-consonant interjections (n, m, ng ...)
    are then always kept apart.
    """
    if options.full_tones:
        return "".join(syllables)
    units = all_spellings(dataclasses.replace(options, rank=False))
    chunks = []
    open_chunk = False  # whether the last chunk may take another syllable
    for syllable in syllables:
        joinable = syllable in units
        if (
            open_chunk
            and joinable
            and count_readings(chunks[-1] + syllable, units) == 1
        ):
            chunks[-1] += syllable
        else:
            chunks.append(syllable)
            open_chunk = joinable
    return " ".join(chunks)


# --- words -----------------------------------------------------------------


def library_pinyin(word):
    """Chinese word -> pinyin syllables with tone digits, as pypinyin has it."""
    return [
        item[0]
        for item in pinyin(word, style=Style.TONE3, neutral_tone_with_five=True)
    ]


@functools.lru_cache(maxsize=None)
def _word_readings():
    return {
        word: reading.split(" ")
        for word, reading in load_tsv(WORD_READINGS_PATH).items()
    }


def chinese_to_pinyin(word, tag=None):
    """Chinese word -> pinyin syllables with tone digits.

    Our own corrections come first: the reading for this kind of word, then
    the reading for this whole word, then what pypinyin says.
    """
    override = READING_OVERRIDES.get((word, tag)) or _word_readings().get(word)
    if override:
        return override
    reading = library_pinyin(word)
    character, particle = ZHE_PARTICLE
    if len(word) > 1 and word.endswith(character) and word not in PHRASES_DICT:
        reading[-1] = particle
    return reading


@functools.lru_cache(maxsize=None)
def _ranks():
    return load_ranks()


def morph_word(word, tag=None, options=STANDARD):
    """Chinese word -> zhongb word, or None if a character has no reading."""
    syllables = [morph_syllable(p, options) for p in chinese_to_pinyin(word, tag)]
    if len(syllables) != len(word) or None in syllables:
        return None
    if options.ranked:
        syllables = [
            syllable + rank_to_suffix(_ranks().get((character, syllable), 0))
            for character, syllable in zip(word, syllables)
        ]
    return join_syllables(syllables, options)


# --- text ------------------------------------------------------------------

# The kinds of piece a text is cut into. They decide where spaces go.
WORD, LATIN, OPEN, CLOSE, SPACE, RAW = range(6)
# Pieces that unmorpher.py turns back into Chinese
CONVERTED = (WORD, OPEN, CLOSE)
SPACE_AFTER = (WORD, LATIN, CLOSE)
SPACE_BEFORE = (WORD, LATIN, OPEN)

TEXT_RE = re.compile(
    rf"(?P<han>[{HAN}]+)"
    r"|(?P<space> +)"
    r"|(?P<latin>[A-Za-z0-9]+(?:\.[0-9]+)*)"
    r"|(?P<other>.)",
    re.DOTALL,
)


def _mark_kind(mark):
    if mark in OPENING_MARKS:
        return OPEN
    if mark in CLOSING_MARKS:
        return CLOSE
    return RAW


def _pieces(text, options):
    """Cut text into (string, kind) pieces, already converted."""
    for match in TEXT_RE.finditer(text):
        kind, value = match.lastgroup, match.group()
        if kind == "han":
            for token in jieba.posseg.cut(value):
                word = morph_word(token.word, token.flag, options)
                yield (word, WORD) if word else (token.word, RAW)
        elif kind == "space":
            yield (value, SPACE)
        elif kind == "latin":
            # A capital first letter tells it apart from zhongb
            yield (value[0].upper() + value[1:], LATIN)
        else:
            mark = PUNCTUATION.get(value, value)
            yield (mark, _mark_kind(mark))


def process_text(text, options=STANDARD):
    """Chinese text -> zhongb.

    Spaces are added between words and around marks. So that unmorpher.py can
    tell them from spaces of the original text, an original run of spaces
    next to converted text is written one space longer.
    """
    pieces = list(_pieces(text, options))
    result = []
    for i, (value, kind) in enumerate(pieces):
        before = pieces[i - 1][1] if i else RAW
        after = pieces[i + 1][1] if i + 1 < len(pieces) else RAW
        if kind == SPACE and (before in CONVERTED or after in CONVERTED):
            value += " "
        elif (
            before in SPACE_AFTER
            and kind in SPACE_BEFORE
            and not (before == kind == LATIN)
        ):
            result.append(" ")
        result.append(value)
    return "".join(result)


def parse_args():
    parser = argparse.ArgumentParser(description="Convert Chinese text to zhongb.")
    parser.add_argument(
        "--input", "-i", type=str, required=True, help="Input text file path"
    )
    parser.add_argument(
        "--no-rank",
        action="store_true",
        help="Leave out the silent suffix that tells same-sounding characters apart",
    )
    parser.add_argument(
        "--no-tone", action="store_true", help="Leave out all tone letters"
    )
    parser.add_argument(
        "--no-silent",
        action="store_true",
        help="Leave out only the neutral tone letter",
    )
    parser.add_argument(
        "--no-buzz", action="store_true", help="Leave out the 'buzzing' vowel (eu)"
    )
    parser.add_argument(
        "--short-er", action="store_true", help="Simplify 'er' to 'r'"
    )
    return parser.parse_args()


def main():
    args = parse_args()
    options = Options(
        tone=not args.no_tone,
        neutral=not args.no_silent,
        buzz=not args.no_buzz,
        rank=not args.no_rank,
        short_er=args.short_er,
    )
    with open(args.input, "r", encoding="utf-8") as f:
        text = f.read()
    with open("result.txt", "w", encoding="utf-8") as f:
        f.write(process_text(text, options))


if __name__ == "__main__":
    main()
