# NOTE "w" can be used to replace a space between two syllables to avoid ambiguity
# For example nijhaojwomav -> ni hao wo ma (you are good, right?)
# NOTE "x" is used to connect RELATED words to introduce a comprehensible compound word
# For example erxshvd -> twenty for countings
# NOTE "y" is used to connect UNRELATED words to form a totally new compound words
# For example heibwzingb -> black whale (a bubble tea franchise)
# NOTE In extreme cases, by having "w", "x" and "y" we can completely drop any whitespaces altogether even though it's not recommended

# NOTE "o" is not hard o but a neutral vowel sound similar to "uh" in English
# NOTE for hard o its "ou"
# NOTE "er" is pronounced as "a" in "duh" in English
# NOTE "eu" is pronounced as a buzzing vowel sound similar to the "er" sound in "her" but with lips rounded
# NOTE "eui" is pronounced as a combination of "eu" + "i", it is the n(ü) in pinyin


# Tones
TONES = "bdjqv"

# Special
UHH_VOWEL = "er"
BUZZING_VOWEL = "eu"
UMLAUTED_VOWEL = "eui"

# Constants
INITIALS = [
    "w",
    "y",
    "b",
    "p",
    "m",
    "f",
    "d",
    "t",
    "n",
    "l",
    "g",
    "k",
    "h",
    "j",
    "q",
    "x",
    "zh",
    "ch",
    "sh",
    "r",
    "z",
    "c",
    "s",
]

FINALS = [
    "a",
    "ai",
    "an",
    "ang",
    "ao",
    "e",
    "ei",
    "en",
    "eng",
    "er",
    "i",
    "ia",
    "ian",
    "iang",
    "iao",
    "ie",
    "in",
    "ing",
    "io",
    "iong",
    "iu",
    "o",
    "ong",
    "ou",
    "u",
    "ua",
    "uai",
    "uan",
    "uang",
    "ue",
    "ui",
    "un",
    "uo",
    "v",
    "van",
    "vn",
]

# Mapping dictionaries
IRREGULARS_MAP = {
    # ue finals
    "xue": ["sh", "ue"],
    "xuan": ["sh", "uen"],
    "yuan": ["y", "uen"],
    "juan": ["j", "uen"],
    "quan": ["q", "uen"],
    # Umlauted finals
    "xu": ["sh", "~"],
    "yu": ["y", "~"],
    "ju": ["j", "~"],
    "qu": ["q", "~"],
    "xun": ["sh", "~n"],
    "yun": ["y", "~n"],
    "jun": ["j", "~n"],
    "qun": ["q", "~n"],
    # Buzzing finals
    "ri": ["r", "-"],
    "zhi": ["zh", "-"],
    "chi": ["ch", "-"],
    "shi": ["sh", "-"],
    "zi": ["j", "-"],
    "ci": ["c", "-"],
    "si": ["s", "-"],
    # uo finals
    "bo": ["b", "uo"],
    "po": ["p", "uo"],
    "mo": ["m", "uo"],
    # Other irregulars
    "ye": ["y", "+"],
    "yan": ["y", "+n"],
    "pie": ["b", "ie"],
}

INITIALS_MORPH_MAP = {
    "w": "u",
    "y": "i",
    "b": "p",
    "p": "ph",
    "d": "t",
    "t": "th",
    "k": "kh",
    "j": "z",
    "q": "c",
    "x": "s",
    "g": "k",
    #
    # Same
    # "m": "m",
    # "f": "f",
    # "n": "n",
    # "l": "l",
    # "h": "h",
    # "zh": "zh",
    # "ch": "ch",
    # "sh": "sh",
    # "r": "r",
    # "z": "z",
    # "c": "c",
    # "s": "s",
}

FINALS_MORPH_MAP = {
    # UHH finals
    "e": UHH_VOWEL,
    "en": UHH_VOWEL + "n",
    "eng": UHH_VOWEL + "ng",
    "er": UHH_VOWEL + "r",
    # Umlauted finals
    "v": UMLAUTED_VOWEL,
    "~": UMLAUTED_VOWEL,
    "~n": UMLAUTED_VOWEL + "n",
    # "~an": UMLAUTED_VOWEL + "an", --- IGNORE ---
    # Buzzing finals
    "-": BUZZING_VOWEL,
    # EHH sounds
    "+": "e",
    "+n": "en",
    "ian": "ien",
    #
    # Same
    # "a": "a",
    # "an": "an",
    # "ang": "ang",
    # "ai": "ai",
    # "ao": "ao",
    # "ei": "ei",
    # "i": "i",
    # "in": "in",
    # "ing": "ing",
    # "ia": "ia",
    # "iang": "iang",
    # "iao": "iao",
    # "ie": "ie",
    # "io": "io",
    # "iong": "iong",
    # "iu": "iu",
    # "o": "o",
    # "ong": "ong",
    # "ou": "ou",
    # "u": "u",
    # "un": "un",
    # "ua": "ua",
    # "uai": "uai",
    # "uan": "uan",
    # "uang": "uang",
    # "ue": "ue",
    # "uen": "uen",
    # "ui": "ui",
    # "uo": "uo",
}

SYMBOL_MORPH_MAP = {
    "，": ",",
    "。": ".",
    "！": "!",
    "？": "?",
    "：": ":",
    "；": ";",
    "“": '"',
    "”": '"',
    '"': "'",
    "（": "(",
    "）": ")",
    "【": "[",
    "】": "]",
    "《": "<",
    "》": ">",
    "、": ",",
    "」": "]",
    "「": "[",
    "』": "]",
    "『": "[",
}
