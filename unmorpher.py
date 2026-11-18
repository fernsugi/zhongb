"""Standard xhong -> Chinese.

Every syllable of standard xhong (sound, tone, rank suffix) stands for one
character, so the text converts back exactly. Text written without the rank
suffix still converts, but each syllable comes back as its most common
character.
"""

import argparse
import re

from lexicon import WORD_RE, load_groups, split_word

PUNCTUATION = {",": "，", ".": "。", "!": "！", "?": "？", ":": "：", ";": "；"}
HAN = r"\u4e00-\u9fff"


class Reverser:
    def __init__(self):
        self.groups = load_groups()

    def word(self, xhong_word):
        """One xhong word -> Chinese, or None if a syllable is not known."""
        characters = ""
        for syllable, rank in split_word(xhong_word) or [("", 0)]:
            group = self.groups.get(syllable, "")
            if rank >= len(group):
                return None
            characters += group[rank]
        return characters

    def text(self, text):
        result = WORD_RE.sub(lambda m: self.word(m.group()) or m.group(), text)
        # Chinese is written without spaces between words
        result = re.sub(rf"(?<=[{HAN}]) (?=[{HAN}])", "", result)
        result = re.sub(
            rf"(?<=[{HAN}])([,.!?:;]) ?", lambda m: PUNCTUATION[m.group(1)], result
        )
        return result


def main():
    parser = argparse.ArgumentParser(description="Convert xhong back to Chinese.")
    parser.add_argument(
        "--input", "-i", type=str, required=True, help="Input xhong file path"
    )
    parser.add_argument(
        "--output", "-o", type=str, default="reverse.txt", help="Output file path"
    )
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        text = f.read()
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(Reverser().text(text))


if __name__ == "__main__":
    main()
