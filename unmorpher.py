"""Standard zhongb -> Chinese.

Every syllable of standard zhongb (sound, tone, rank suffix) stands for one
character, so the text converts back exactly. Text written without the rank
suffix still converts, but each syllable comes back as its most common
character.
"""

import argparse
import re

from const import PUNCTUATION
from lexicon import load_groups, split_word

CHINESE_MARK = {zhongb: chinese for chinese, zhongb in PUNCTUATION.items()}
TEXT_RE = re.compile(
    r"(?P<word>[a-z]+)"
    r"|(?P<space> +)"
    # Latin text and numbers were not converted, so their dots stay dots
    r"|(?P<latin>[A-Z0-9][A-Za-z0-9]*(?:\.[0-9]+)*)"
    r"|(?P<other>.)",
    re.DOTALL,
)


class Reverser:
    def __init__(self):
        self.groups = load_groups()

    def word(self, zhongb_word):
        """One zhongb word -> Chinese, or None if it is not standard zhongb."""
        characters = ""
        for syllable, rank in split_word(zhongb_word) or [("", 0)]:
            group = self.groups.get(syllable, "")
            if rank >= len(group):
                return None
            characters += group[rank]
        return characters

    def _pieces(self, text):
        """Cut text into (string, converted) pieces; spaces come as None."""
        for match in TEXT_RE.finditer(text):
            kind, value = match.lastgroup, match.group()
            if kind == "space":
                yield (value, None)
            elif kind == "word":
                chinese = self.word(value)
                yield (chinese or value, chinese is not None)
            elif kind == "latin":
                yield (value, False)
            else:
                yield (CHINESE_MARK.get(value, value), value in CHINESE_MARK)

    def text(self, text):
        """zhongb text -> Chinese text.

        morpher.py wrote one extra space wherever spaces touch converted
        text, so one space is taken back out of every such run.
        """
        pieces = list(self._pieces(text))
        result = []
        for i, (value, converted) in enumerate(pieces):
            if converted is None:
                before = i > 0 and pieces[i - 1][1]
                after = i + 1 < len(pieces) and pieces[i + 1][1]
                if before or after:
                    value = value[1:]
            result.append(value)
        return "".join(result)


def main():
    parser = argparse.ArgumentParser(description="Convert zhongb back to Chinese.")
    parser.add_argument(
        "--input", "-i", type=str, required=True, help="Input zhongb file path"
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
