from pypinyin import pinyin, Style
import jieba
import re

# OPTIONS
TONE_MARK = True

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
    "xu": ["sh", "v"],
    "xue": ["sh", "ue"],
    "xuan": ["sh", "uen"],
    "yuan": ["y", "uen"],
    "juan": ["j", "uen"],
    "quan": ["q", "uen"],
    "xun": ["sh", "vn"],
    "yun": ["y", "vn"],
    "jun": ["j", "vn"],
    "qun": ["q", "vn"],
    "yu": ["y", "v"],
    "ju": ["j", "v"],
    "qu": ["q", "v"],
    "ri": ["r", "-"],
    "zhi": ["zh", "-"],
    "chi": ["ch", "-"],
    "shi": ["sh", "-"],
    "zi": ["j", "-"],
    "ci": ["c", "-"],
    "si": ["s", "-"],
    "ye": ["y", "+"],
    "yan": ["y", "+n"],
}

INITIALS_MORPH_MAP = {
    "w": "u",
    "y": "i",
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
    "j": "x",
    "q": "c",
    "x": "s",
    "zh": "xh",
    "ch": "ch",
    "sh": "sh",
    "r": "r",
    "z": "x",
    "c": "c",
    "s": "s",
}

FINALS_MORPH_MAP = {
    "a": "a",
    "ai": "ai",
    "an": "an",
    "ang": "ang",
    "ao": "ao",
    "e": "z",
    "ei": "ei",
    "en": "zn",
    "eng": "zng",
    "er": "zr",
    "i": "i",
    "ia": "ia",
    "ian": "ien",
    "iang": "iang",
    "iao": "iao",
    "ie": "ie",
    "in": "in",
    "ing": "ing",
    "io": "io",
    "iong": "iong",
    "iu": "iu",
    "o": "o",
    "ong": "ong",
    "ou": "ou",
    "u": "u",
    "ua": "ua",
    "uai": "uai",
    "uan": "uan",
    "uang": "uang",
    "ue": "ue",
    "ui": "ui",
    "un": "un",
    "uo": "uo",
    "v": "j",
    "van": "van",
    "vn": "vn",
    "uen": "uen",
    "-": "v",
    "+": "e",
    "+n": "en",
}

# FINALS_MORPH_MAP = {
#     'a': 'a', 'ai': 'ai', 'an': 'an', 'ang': 'ang', 'ao': 'ao', 'e': 'q', 'ei': 'ei',
#     'en': 'qn', 'eng': 'qng', 'er': 'qr', 'i': 'i', 'ia': 'ia', 'ian': 'ien', 'iang': 'iang',
#     'iao': 'iao', 'ie': 'ie', 'in': 'in', 'ing': 'ing', 'io': 'io', 'iong': 'iong',
#     'iu': 'iu', 'o': 'o', 'ong': 'ong', 'ou': 'ou', 'u': 'u', 'ua': 'ua', 'uai': 'uai',
#     'uan': 'uan', 'uang': 'uang', 'ue': 'ue', 'ui': 'ui', 'un': 'un', 'uo': 'uo',
#     'v': 'd', 'van': 'dan', 'vn': 'dn', 'uen': 'uen', '-': 'b', '+': 'e'
# } Version 1

SYMBOL_MORPH_MAP = {
    "，": ",",
    "。": ".",
    "！": "!",
    "？": "?",
    "：": ":",
    "；": ";",
    "“": '"',
    "”": '"',
    """: "'", """: "'",
    "（": "(",
    "）": ")",
    "【": "[",
    "】": "]",
    "《": "<",
    "》": ">",
    "、": ",",
}


def chinese_to_pinyin(sentence):
    pinyin_list = pinyin(sentence, style=Style.TONE3, neutral_tone_with_five=True)
    return " ".join([item[0] for item in pinyin_list])


def split_initials_and_finals(word):
    word_without_tone = word[:-1]
    if not word_without_tone.isalpha():
        return (word, "")

    if word_without_tone in FINALS:
        return ("", word_without_tone)

    for i in range(1, len(word_without_tone) + 1):
        if word_without_tone[:i] in INITIALS and word_without_tone[i:] in FINALS:
            return IRREGULARS_MAP.get(
                word_without_tone, (word_without_tone[:i], word_without_tone[i:])
            )

    return ("", word_without_tone)


def morph_initial(initial):
    if not initial:
        return ""
    return SYMBOL_MORPH_MAP.get(initial, INITIALS_MORPH_MAP.get(initial, initial))


def morph_final(final):
    return FINALS_MORPH_MAP.get(final, final)


def get_word_tones(word):
    if not TONE_MARK:
        return ""
    if not word[:-1].isalpha():
        return ""
    return word[-1].translate(str.maketrans("12345", "bdyqw"))
    # return word[-1].translate(str.maketrans('12345', 'vwxyz')) Version 1


def morph_word(word):
    if not word or word[0].isupper():
        return word
    initial, final = split_initials_and_finals(word)
    return f"{morph_initial(initial)}{morph_final(final)}{get_word_tones(word)}"


def process_text(text):
    text = text.upper()
    j_list = " ".join(jieba.cut(text)).split(" ")
    print(" ".join(j_list))

    morphed_sentence = ""
    for i in j_list:
        res = ""
        res += chinese_to_pinyin(i) + " "
        split_string = res.split(" ")
        new_list = []
        for i in split_string:
            new_list.append(morph_word(i))
        pinyin_result = "".join(new_list)
        morphed_sentence += pinyin_result + " "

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

    return morphed_sentence


def main():
    with open("text.txt", "r") as f:
        text = f.read()

    result = process_text(text)

    with open("result.txt", "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
