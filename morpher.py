import argparse
import functools
import re

from const import (
    TONES,
    BUZZ,
    INITIAL_SPELLING,
    PALATAL_OF,
    FINAL_SPELLING,
    ZERO_INITIAL_SPELLING,
    SYLLABIC,
    READING_OVERRIDES,
    SYMBOL_MORPH_MAP,
)

PINYIN_RE = re.compile(r"^([a-zêü]+)([1-5])$")
BUZZ_INITIALS = ("zh", "ch", "sh", "r", "z", "c", "s")
# Longest first so "zh" wins over "z"
INITIALS_BY_LENGTH = sorted(INITIAL_SPELLING, key=len, reverse=True)


# --- pinyin -> sound -------------------------------------------------------


def pinyin_to_sound(syllable):
    """Toneless pinyin -> (initial, final) in the canonical form of const.py."""
    s = syllable.replace("v", "ü")
    if s in SYLLABIC:
        return ("", s)

    if s[0] == "y":
        if s.startswith("yu"):
            return ("", "ü" + s[2:])
        rest = s[1:]
        final = rest if rest.startswith("i") else "i" + rest
        return ("", {"iu": "iou"}.get(final, final))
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
    final = {"iu": "iou", "ui": "uei", "un": "uen"}.get(final, final)
    return (initial, final)


# --- sound -> xhong --------------------------------------------------------


def spell_sound(initial, final, buzz=True):
    """(initial, final) -> toneless xhong spelling. KeyError if unknown."""
    if final in SYLLABIC and not initial:
        return final
    if not initial:
        return ZERO_INITIAL_SPELLING[final]
    if final == BUZZ and not buzz:
        return INITIAL_SPELLING[initial]
    return INITIAL_SPELLING[initial] + FINAL_SPELLING[final]


def spell_tone(tone, tone_mark=True, silent=True):
    if not tone_mark or (tone == "5" and not silent):
        return ""
    return TONES[int(tone) - 1]


def morph_word(word, tone_mark=True, silent=True, buzz=True):
    """One pinyin syllable with tone digit ("zhong1") -> xhong ("zhongb").

    Anything that is not a pinyin syllable is returned untouched.
    """
    match = PINYIN_RE.match(word)
    if not match:
        return SYMBOL_MORPH_MAP.get(word, word)
    try:
        body = spell_sound(*pinyin_to_sound(match.group(1)), buzz=buzz)
    except KeyError:
        return word
    return body + spell_tone(match.group(2), tone_mark, silent)


# --- xhong -> sound (the reading direction, used to check the rule) --------

_SPELLING_TO_INITIAL = {}
for _sound, _spelling in INITIAL_SPELLING.items():
    # z / c / s are listed twice (pinyin z and j ...); keep the plain one here
    if _sound not in PALATAL_OF.values():
        _SPELLING_TO_INITIAL[_spelling] = _sound
_SPELLING_TO_FINAL = {v: k for k, v in FINAL_SPELLING.items()}
_SPELLING_TO_ZERO_FINAL = {v: k for k, v in ZERO_INITIAL_SPELLING.items()}
_INITIAL_SPELLINGS_BY_LENGTH = sorted(_SPELLING_TO_INITIAL, key=len, reverse=True)


def read_syllable(xhong):
    """Toned xhong syllable -> (initial, final, tone digit), using only the table.

    Returns None if the spelling is not a valid syllable.
    """
    if len(xhong) < 2 or xhong[-1] not in TONES:
        return None
    body, tone = xhong[:-1], str(TONES.index(xhong[-1]) + 1)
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
def _all_spellings(tone_mark, silent, buzz):
    """Every syllable-with-tone that exists, spelled under the given options."""
    from pypinyin.constants import PINYIN_DICT
    from pypinyin.contrib.tone_convert import to_tone3

    spellings = set()
    for readings in PINYIN_DICT.values():
        for reading in readings.split(","):
            syllable = to_tone3(reading, v_to_u=False, neutral_tone_with_five=True)
            # Bare-consonant interjections always stand alone, see join_syllables
            if syllable[:-1] in SYLLABIC:
                continue
            spelled = morph_word(syllable, tone_mark, silent, buzz)
            if spelled.isascii() and spelled.isalpha():
                spellings.add(spelled)
    return frozenset(spellings)


def _count_readings(text, units):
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


def join_syllables(syllables, tone_mark=True, silent=True, buzz=True):
    """Join the syllables of one word.

    With every tone written the syllables simply run together. When tones are
    left out, a space is put wherever the joined letters could be read as
    different syllables, so one spelling still gives one sound: a run of
    letters that is a whole syllable is that syllable, and any other run
    splits in exactly one way. The bare-consonant interjections (n, m, ng ...)
    are then always kept apart.
    """
    if tone_mark and silent:
        return "".join(syllables)
    units = _all_spellings(tone_mark, silent, buzz)
    chunks = []
    open_chunk = False  # whether the last chunk may take another syllable
    for syllable in syllables:
        joinable = syllable in units
        if (
            open_chunk
            and joinable
            and _count_readings(chunks[-1] + syllable, units) == 1
        ):
            chunks[-1] += syllable
        else:
            chunks.append(syllable)
            open_chunk = joinable
    return " ".join(chunks)


# --- text ------------------------------------------------------------------


def chinese_to_pinyin(word, tag=None):
    from pypinyin import pinyin, Style

    override = READING_OVERRIDES.get((word, tag))
    if override:
        return override
    return [
        item[0]
        for item in pinyin(word, style=Style.TONE3, neutral_tone_with_five=True)
    ]


def process_text(text, tone_mark=True, silent=True, buzz=True, rank=True):
    """Chinese text -> xhong.

    Standard xhong (the default) writes every syllable in full: sound, tone
    letter, and a silent rank suffix when a more common character has the
    same sound (see lexicon.py). That form converts back to Chinese exactly.

    The suffix needs the full spelling before it, so leaving out tones or the
    buzzing vowel leaves out the suffix too.
    """
    import jieba.posseg

    rank = rank and tone_mark and silent and buzz
    ranks = {}
    if rank:
        from lexicon import load_ranks, rank_to_suffix

        ranks = load_ranks()

    # Latin text is upper-cased so it can be told apart from xhong
    text = text.upper()

    morphed_sentence = ""
    for token in jieba.posseg.cut(text):
        syllables = [
            morph_word(p, tone_mark, silent, buzz)
            for p in chinese_to_pinyin(token.word, token.flag)
        ]
        if rank and len(syllables) == len(token.word):
            syllables = [
                syllable + rank_to_suffix(ranks.get((character, syllable), 0))
                for character, syllable in zip(token.word, syllables)
            ]
        morphed_sentence += join_syllables(syllables, tone_mark, silent, buzz) + " "

    # Remove spaces before symbols
    morphed_sentence = (
        morphed_sentence.replace(" ,", ",")
        .replace(" .", ".")
        .replace(" !", "!")
        .replace(" ?", "?")
        .replace(" :", ":")
        .replace(" ;", ";")
        .replace(' "', '"')
        .replace(" '", "'")
        .replace(" [", "[")
        .replace(" ]", "]")
        .replace(" <", "<")
        .replace(" >", ">")
        .replace('" ', '"')
    )

    # Remove multiple spaces due to jieba with regex
    morphed_sentence = re.sub(" +", " ", morphed_sentence)

    # remove whitespace at the end of each line
    morphed_sentence = re.sub(" +\n", "\n", morphed_sentence)

    # remove whitespace at the front of each line
    morphed_sentence = re.sub("\n +", "\n", morphed_sentence)

    # remove "[ " space
    morphed_sentence = morphed_sentence.replace("[ ", " [")

    return morphed_sentence


def parse_args():
    parser = argparse.ArgumentParser(description="Convert Chinese text to xhong.")
    parser.add_argument(
        "--input", "-i", type=str, required=True, help="Input text file path"
    )
    parser.add_argument(
        "--no-tone",
        action="store_true",
        help="Leave out all tone letters",
        default=False,
    )
    parser.add_argument(
        "--no-silent",
        action="store_true",
        help="Leave out only the neutral tone letter",
        default=False,
    )
    parser.add_argument(
        "--no-buzz",
        action="store_true",
        help="Leave out the 'buzzing' vowel (eu)",
        default=False,
    )
    parser.add_argument(
        "--no-rank",
        action="store_true",
        help="Leave out the silent suffix that tells same-sounding characters apart",
        default=False,
    )
    return parser.parse_args()


def main():
    args = parse_args()
    with open(args.input, "r", encoding="utf-8") as f:
        text = f.read()

    result = process_text(
        text,
        tone_mark=not args.no_tone,
        silent=not args.no_silent,
        buzz=not args.no_buzz,
        rank=not args.no_rank,
    )

    with open("result.txt", "w", encoding="utf-8") as f:
        f.write(result)


if __name__ == "__main__":
    main()
