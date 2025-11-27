# NOTE the letter "x" is used to connect two related words/syllables

# Tones
TONES = "bdyqj"

UHH_VOWEL = "e"
# NOTE "ie" is always pronounced as EHH sound in this system
EHH_VOWEL = "ie"
UMLAUTED_VOWEL = "w"
BUZZING_VOWEL = "v"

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
    # for reference only
    # "ie": "ie", # EHH_VOWEL
    # "ei": "ei", # FLIPPED_EHH
    #
    "+": EHH_VOWEL,
    "+n": EHH_VOWEL + "n",
    "ue": "u" + EHH_VOWEL,
    "uen": "u" + EHH_VOWEL + "n",
    "ian": "i" + EHH_VOWEL + "n",
    #
    # Same
    # "a": "a",
    # "ai": "ai",
    # "an": "an",
    # "ang": "ang",
    # "ao": "ao",
    # "i": "i",
    # "ia": "ia",
    # "iang": "iang",
    # "iao": "iao",
    # "in": "in",
    # "ing": "ing",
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
