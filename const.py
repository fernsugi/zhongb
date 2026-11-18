# zhongb spelling table.
#
# The one rule: one combination of letters produces exactly one sound.
# test_zhongb.py enforces it for every Mandarin syllable.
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

# Single characters whose reading depends on what kind of word they are.
# Keyed by (word, jieba part-of-speech tag): a adjective, d adverb, n noun,
# q measure word, m number, v verb, u* particle. Only the readings pypinyin
# does not already give are listed. Whole words go in word_readings.tsv.
READING_OVERRIDES = {
    # Particles, all said "de" / "zhe"
    ("地", "uv"): ["de5"],
    ("得", "ud"): ["de5"],
    ("著", "uz"): ["zhe5"],
    ("著", "n"): ["zhe5"],
    ("著", "v"): ["zhe5"],
    # Adjective or adverb reading
    ("长", "a"): ["chang2"],
    ("重", "d"): ["chong2"],
    ("干", "a"): ["gan1"],
    ("散", "a"): ["san3"],
    # Verb reading
    ("还", "v"): ["huan2"],
    ("为", "v"): ["wei2"],
    ("教", "v"): ["jiao1"],
    ("量", "v"): ["liang2"],
    ("种", "v"): ["zhong4"],
    ("数", "v"): ["shu3"],
    ("处", "v"): ["chu3"],
    ("中", "v"): ["zhong4"],
    ("弹", "v"): ["tan2"],
    ("嚼", "v"): ["jiao2"],
    ("钉", "v"): ["ding4"],
    ("缝", "v"): ["feng2"],
    ("铺", "v"): ["pu1"],
    ("扇", "v"): ["shan1"],
    ("恶", "v"): ["wu4"],
    # Noun or measure-word reading
    ("只", "q"): ["zhi1"],
    ("只", "m"): ["zhi1"],
    ("行", "q"): ["hang2"],
    ("卷", "q"): ["juan4"],
    ("卷", "n"): ["juan4"],
    ("觉", "n"): ["jiao4"],
    ("传", "n"): ["zhuan4"],
    ("曲", "n"): ["qu3"],
}

# In text converted from traditional characters 著 stands for the particle 着
# at the end of a verb (看著). Words that really end in 著 (名著, 显著) are
# known to pypinyin and keep their reading.
ZHE_PARTICLE = ("著", "zhe5")

# Chinese punctuation -> zhongb. Every mark has its own spelling so the text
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

# How the zhongb marks sit next to words: opening marks hug the word after
# them, closing marks hug the word before them.
OPENING_MARKS = "([{<"
CLOSING_MARKS = ",.!?:;/)]}>"
