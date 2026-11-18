"""Checks the one rule of xhong: one spelling produces exactly one sound.

Run with:  python -m unittest test_xhong
"""

import collections
import unittest

from pypinyin.constants import PINYIN_DICT
from pypinyin.contrib.tone_convert import to_normal

import lexicon
from const import TONES
from morpher import (
    _all_spellings,
    _count_readings,
    join_syllables,
    morph_word,
    pinyin_to_sound,
    read_syllable,
)

SOUND_LETTERS = set("acefghiklmnoprstuyz")


def all_pinyin_syllables():
    """Every toneless syllable of every reading pypinyin knows."""
    syllables = set()
    for codepoint, readings in PINYIN_DICT.items():
        if 0x4E00 <= codepoint <= 0x9FFF:
            for reading in readings.split(","):
                syllables.add(to_normal(reading, v_to_u=False))
    return sorted(syllables)


class OneSpellingOneSound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.syllables = all_pinyin_syllables()

    def test_covers_all_of_mandarin(self):
        self.assertGreaterEqual(len(self.syllables), 400)
        for syllable in self.syllables:
            spelled = morph_word(syllable + "1")
            self.assertEqual(spelled[-1], TONES[0], syllable)
            self.assertLessEqual(set(spelled[:-1]), SOUND_LETTERS, syllable)

    def test_no_two_sounds_share_a_spelling(self):
        sounds_by_spelling = collections.defaultdict(set)
        for syllable in self.syllables:
            sounds_by_spelling[morph_word(syllable + "1")].add(
                pinyin_to_sound(syllable)
            )
        clashes = {k: v for k, v in sounds_by_spelling.items() if len(v) > 1}
        self.assertEqual(clashes, {})

    def test_spelling_reads_back_to_the_same_sound(self):
        for syllable in self.syllables:
            for tone in "12345":
                spelled = morph_word(syllable + tone)
                self.assertEqual(
                    read_syllable(spelled),
                    pinyin_to_sound(syllable) + (tone,),
                    f"{syllable}{tone} -> {spelled}",
                )

    def test_tone_and_connector_letters_never_spell_sounds(self):
        for syllable in self.syllables:
            body = morph_word(syllable + "1")[:-1]
            self.assertFalse(set(body) & set(TONES + "wx"), syllable)

    def test_joined_toned_syllables_read_one_way(self):
        units = _all_spellings(True, True, True)
        for word in ["sibanb", "sienb", "phidaoj", "zyedtingq", "uojmernv"]:
            self.assertEqual(_count_readings(word, units), 1, word)

    def test_lossy_options_stay_unambiguous(self):
        for options in [(False, True, True), (True, False, True), (False, True, False)]:
            units = _all_spellings(*options)
            for pinyin in (["xi1", "an1"], ["duo1", "xie4"], ["ta1", "men5"]):
                syllables = [morph_word(p, *options) for p in pinyin]
                for chunk in join_syllables(syllables, *options).split(" "):
                    # A chunk is either one whole syllable or splits one way
                    if chunk not in units:
                        self.assertEqual(_count_readings(chunk, units), 1, chunk)
        self.assertEqual(join_syllables(["tuo", "sie"], False), "tuo sie")
        self.assertEqual(join_syllables(["si", "an"], False), "sian")
        self.assertEqual(join_syllables(["n", "a"], False), "n a")


class Examples(unittest.TestCase):
    def test_examples(self):
        examples = {
            "ni3": "nij",
            "bie2": "pied",
            "pie1": "phieb",
            "lve4": "lyeq",
            "nve4": "nyeq",
            "xue2": "syed",
            "xu1": "syb",
            "xuan3": "syenj",
            "jue2": "zyed",
            "juan1": "zyenb",
            "zuan1": "zuanb",
            "quan2": "cyend",
            "yue4": "iyeq",
            "yu3": "iyj",
            "yun2": "iynd",
            "lv3": "lyj",
            "nv3": "nyj",
            "zi4": "zeuq",
            "ji3": "zij",
            "shi4": "sheuq",
            "de5": "terv",
            "er4": "errq",
            "wo3": "uoj",
            "wen4": "uernq",
            "fo2": "fuod",
            "bo1": "puob",
        }
        for pinyin, xhong in examples.items():
            self.assertEqual(morph_word(pinyin), xhong, pinyin)

    def test_no_buzz_only_drops_the_buzzing_vowel(self):
        self.assertEqual(morph_word("zi4", buzz=False), "zq")
        self.assertEqual(morph_word("lv3", buzz=False), "lyj")
        self.assertEqual(morph_word("ju4", buzz=False), "zyq")

    def test_non_pinyin_is_left_alone(self):
        self.assertEqual(morph_word("ABC"), "ABC")
        self.assertEqual(morph_word("，"), ",")
        self.assertEqual(morph_word("7"), "7")


class HomophoneRanks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = lexicon.load_groups()

    def test_suffix_and_rank_convert_both_ways(self):
        self.assertEqual(
            [lexicon.rank_to_suffix(r) for r in (0, 1, 5, 6, 30, 31)],
            ["", "b", "v", "bb", "vv", "bbb"],
        )
        for rank in range(500):
            self.assertEqual(
                lexicon.suffix_to_rank(lexicon.rank_to_suffix(rank)), rank
            )

    def test_suffix_is_split_off_after_the_tone(self):
        self.assertEqual(lexicon.split_suffix("thab"), ("thab", 0))
        self.assertEqual(lexicon.split_suffix("thabd"), ("thab", 2))
        self.assertEqual(lexicon.split_suffix("cyendliqb"), ("cyendliq", 1))
        self.assertIsNone(lexicon.split_suffix("ABC"))

    def test_every_ranked_word_has_its_own_spelling(self):
        seen = {}
        for spelling, words in self.groups.items():
            self.assertGreater(len(words), 1, spelling)
            self.assertEqual(len(set(words)), len(words), spelling)
            for rank, word in enumerate(words):
                written = spelling + lexicon.rank_to_suffix(rank)
                self.assertNotIn(written, seen)
                seen[written] = word
                # and it reads back to the same word
                base, read_rank = lexicon.split_suffix(written)
                self.assertEqual(self.groups[base][read_rank], word)

    def test_spellings_in_the_list_are_valid_xhong(self):
        units = _all_spellings(True, True, True)
        for spelling in list(self.groups)[::50]:
            self.assertEqual(_count_readings(spelling, units), 1, spelling)

    def test_hand_picked_order(self):
        self.assertEqual(self.groups["thab"][:3], ["他", "她", "它"])
        self.assertEqual(self.groups["terv"], ["的", "地", "得"])
        self.assertEqual(self.groups["cyendliq"][:2], ["权力", "权利"])


if __name__ == "__main__":
    unittest.main()
