"""xhong -> Chinese, for text written with `morpher.py --rank`.

Words the dictionary does not know (names, mostly) are left in xhong.
"""

import argparse
import re

from lexicon import load_groups, load_unique_words, split_suffix

PUNCTUATION = {",": "，", ".": "。", "!": "！", "?": "？", ":": "：", ";": "；"}
HAN = r"一-鿿"


class Reverser:
    def __init__(self):
        self.groups = load_groups()
        self.unique = load_unique_words()

    def word(self, xhong_word):
        """One xhong word -> Chinese word, or None if it is not known."""
        parts = split_suffix(xhong_word)
        if not parts:
            return None
        spelling, rank = parts
        if spelling in self.groups:
            words = self.groups[spelling]
            return words[rank] if rank < len(words) else None
        return self.unique.get(spelling) if rank == 0 else None

    def text(self, text):
        result = re.sub(r"[a-z]+", lambda m: self.word(m.group()) or m.group(), text)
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
