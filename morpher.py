from pypinyin import pinyin, Style
import jieba
import re
from const import (
    TONES,
    INITIALS,
    FINALS,
    INITIALS_MORPH_MAP,
    FINALS_MORPH_MAP,
    SYMBOL_MORPH_MAP,
    IRREGULARS_MAP,
    BUZZING_VOWEL,
)
import argparse

parser = argparse.ArgumentParser(description="Process some text.")
# Required arg for input file
parser.add_argument(
    "--input", "-i", type=str, required=True, help="Input text file path"
)
# Arg to remove tone marks
parser.add_argument(
    "--no-tone",
    action="store_true",
    help="Remove tone marks from zhong",
    default=False,
)
# Arg to remove silent tone
parser.add_argument(
    "--no-silent",
    action="store_true",
    help="Remove only 5th (silent tone) from zhong",
    default=False,
)
# Arg to remove "buzzing" vowel
parser.add_argument(
    "--no-buzz",
    action="store_true",
    help="Remove only 'buzzing' vowel from zhong",
    default=False,
)
args = parser.parse_args()


# OPTIONS
TONE_MARK = not args.no_tone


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
    return word[-1].translate(str.maketrans("12345", TONES))


def morph_word(word):
    if not word or word[0].isupper():
        return word
    initial, final = split_initials_and_finals(word)
    return f"{morph_initial(initial)}{morph_final(final)}{get_word_tones(word)}"


def process_text(text):
    text = text.upper()
    j_list = " ".join(jieba.cut(text)).split(" ")
    # print(" ".join(j_list)) # --- DEBUG ---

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

    # remove "[ " space
    morphed_sentence = morphed_sentence.replace("[ ", " [")

    # remove silent tone if option is set
    if args.no_silent:
        morphed_sentence = morphed_sentence.replace(TONES[-1], "")

    # remove buzzing vowel if option is set
    if args.no_buzz:
        morphed_sentence = morphed_sentence.replace(BUZZING_VOWEL, "")

    return morphed_sentence


def main():
    with open(args.input, "r") as f:
        text = f.read()

    result = process_text(text)

    with open("result.txt", "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
