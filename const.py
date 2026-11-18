# xhong spelling table.
#
# The one rule: one combination of letters produces exactly one sound.
# test_xhong.py enforces it for every Mandarin syllable.
#
# Letters
#   a c e f g h i k l m n o p r s t u y z   spell sounds
#   b d j q v                               tones 1 2 3 4 and neutral
#   x                                       joins RELATED words into one compound
#   w                                       joins UNRELATED words into a new compound
# Everything else is separated by a space.
#
# A syllable is: [initial] + final + tone letter.
# The tone letter always ends the syllable, so joined syllables never run
# into each other.
#
# Reading notes
#   p t k        unaspirated (pinyin b d g);  ph th kh are the aspirated ones
#   z c s        before "i" or "y" they are pinyin j q x, elsewhere pinyin z c s
#   er           the neutral "uh" vowel (pinyin e in "de", "en", "eng")
#   err          pinyin er
#   e            the "eh" vowel, only next to i / y or alone (pinyin ie, ian, üe, ê)
#   eu           the buzzing vowel of pinyin zi ci si zhi chi shi ri
#   y            pinyin ü, always
#   o            only in o, uo, ou, ong, ao as in pinyin
#   i / u first  a syllable with no consonant starts with its glide:
#                ii (yi), uu (wu), iy (yu), iou (you), uei (wei), uern (wen)

# Tones 1, 2, 3, 4, neutral
TONES = "bdjqv"

# Letters that spell sounds
SOUND_LETTERS = "acefghiklmnoprstuyz"

# Regex character class body for Chinese characters
HAN = r"\u3007\u3400-\u4dbf\u4e00-\u9fff\U00020000-\U000323af"

# Connectors, written between two words by the writer (the converter never
# guesses them).
RELATED_CONNECTOR = "x"
UNRELATED_CONNECTOR = "w"

# Sounds are held as (initial, final) in a canonical form before spelling:
#   initial  a pinyin consonant, or "" when there is none
#   final    the full pinyin final: "iou" not "iu", "uei" not "ui",
#            "uen" not "un", "ü" for every ü, BUZZ for the vowel of zi/zhi
BUZZ = "-"

# Initial sound -> spelling
INITIAL_SPELLING = {
    "b": "p",
    "p": "ph",
    "m": "m",
    "f": "f",
    "d": "t",
    "t": "th",
    "n": "n",
    "l": "l",
    "g": "k",
    "k": "kh",
    "h": "h",
    "j": "z",
    "q": "c",
    "x": "s",
    "zh": "zh",
    "ch": "ch",
    "sh": "sh",
    "r": "r",
    "z": "z",
    "c": "c",
    "s": "s",
}

# Initials that are told apart from z / c / s only by the "i" or "y" after them
PALATAL_OF = {"z": "j", "c": "q", "s": "x"}

# Final sound -> spelling after a consonant
FINAL_SPELLING = {
    "a": "a",
    "ai": "ai",
    "an": "an",
    "ang": "ang",
    "ao": "ao",
    "e": "er",
    "ei": "ei",
    "en": "ern",
    "eng": "erng",
    "o": "o",
    "ou": "ou",
    "ong": "ong",
    "i": "i",
    "ia": "ia",
    "ian": "ien",
    "iang": "iang",
    "iao": "iao",
    "ie": "ie",
    "in": "in",
    "ing": "ing",
    "iong": "iong",
    "iou": "iu",
    "u": "u",
    "ua": "ua",
    "uai": "uai",
    "uan": "uan",
    "uang": "uang",
    "uei": "ui",
    "uen": "un",
    "uo": "uo",
    "ü": "y",
    "üe": "ye",
    "üan": "yen",
    "ün": "yn",
    BUZZ: "eu",
}

# Final sound -> spelling when the syllable has no consonant
ZERO_INITIAL_SPELLING = {
    "a": "a",
    "ai": "ai",
    "an": "an",
    "ang": "ang",
    "ao": "ao",
    "e": "er",
    "ei": "ei",
    "en": "ern",
    "eng": "erng",
    "er": "err",
    "ê": "e",
    "o": "o",
    "ou": "ou",
    "i": "ii",
    "ia": "ia",
    "ian": "ien",
    "iang": "iang",
    "iao": "iao",
    "ie": "ie",
    "in": "iin",
    "ing": "iing",
    "io": "io",
    "iong": "iong",
    "iou": "iou",
    "u": "uu",
    "ua": "ua",
    "uai": "uai",
    "uan": "uan",
    "uang": "uang",
    "uei": "uei",
    "uen": "uern",
    "ueng": "uerng",
    "uong": "uong",
    "uo": "uo",
    "ü": "iy",
    "üe": "iye",
    "üan": "iyen",
    "ün": "iyn",
}

# Interjections that are a bare consonant (嗯 呣 哼); spelled as they are
SYLLABIC = ["hng", "hm", "ng", "m", "n"]

# Characters whose reading is wrong or has no tone in pypinyin's own table
CHARACTER_READINGS = {
    "爠": "qú",
}

# Readings pypinyin gets wrong. Keyed by (word, jieba part-of-speech tag).
# 地 and 得 as particles are both said "de".
READING_OVERRIDES = {
    ("地", "uv"): ["de5"],
    ("得", "ud"): ["de5"],
}

# Chinese punctuation -> xhong. Every mark has its own spelling so the text
# converts back exactly; marks that are not listed are written as they are.
# The same ASCII mark in a Chinese text is treated as its Chinese twin.
PUNCTUATION = {
    "，": ",",
    "。": ".",
    "！": "!",
    "？": "?",
    "：": ":",
    "；": ";",
    "、": "/",
    "（": "(",
    "）": ")",
    "「": "[",
    "」": "]",
    "『": "{",
    "』": "}",
    "《": "<",
    "》": ">",
}

# How the xhong marks sit next to words: opening marks hug the word after
# them, closing marks hug the word before them.
OPENING_MARKS = "([{<"
CLOSING_MARKS = ",.!?:;/)]}>"
