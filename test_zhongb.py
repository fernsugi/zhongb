"""Checks the one rule of zhongb: one spelling produces exactly one sound.

Also checks that standard zhongb converts back to the same Chinese text.

Run with:  python -m unittest test_zhongb
"""

import collections
import unittest

from pypinyin.constants import PINYIN_DICT
from pypinyin.contrib.tone_convert import to_normal, to_tone3

import lexicon
from const import PUNCTUATION, SOUND_LETTERS, TONES
from morpher import (
    Options,
    all_spellings,
    count_readings,
    join_syllables,
    morph_syllable,
    morph_word,
    pinyin_to_sound,
    process_text,
    read_syllable,
)
from unmorpher import Reverser

NO_RANK = Options(rank=False)
NO_TONE = Options(tone=False)
NO_NEUTRAL = Options(neutral=False)
NO_BUZZ = Options(buzz=False)
SHORT_ER = Options(short_er=True)


def all_pinyin_syllables():
    """Every toneless syllable of every reading pypinyin knows."""
    syllables = set()
    for readings in PINYIN_DICT.values():
        for reading in readings.split(","):
            syllables.add(to_normal(reading, v_to_u=False))
    return sorted(syllables)


def all_character_readings():
    """(character, pinyin with tone digit) for everything pypinyin knows."""
    for codepoint, readings in PINYIN_DICT.items():
        for reading in readings.split(","):
            yield chr(codepoint), to_tone3(
                reading, v_to_u=False, neutral_tone_with_five=True
            )


class OneSpellingOneSound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.syllables = all_pinyin_syllables()

    def test_covers_all_of_mandarin(self):
        self.assertGreaterEqual(len(self.syllables), 400)
        for syllable in self.syllables:
            spelled = morph_syllable(syllable + "1")
            self.assertIsNotNone(spelled, syllable)
            self.assertEqual(spelled[-1], TONES[0], syllable)
            self.assertLessEqual(set(spelled[:-1]), set(SOUND_LETTERS), syllable)

    def test_no_two_sounds_share_a_spelling(self):
        sounds_by_spelling = collections.defaultdict(set)
        for syllable in self.syllables:
            sounds_by_spelling[morph_syllable(syllable + "1")].add(
                pinyin_to_sound(syllable)
            )
        clashes = {k: v for k, v in sounds_by_spelling.items() if len(v) > 1}
        self.assertEqual(clashes, {})

    def test_spelling_reads_back_to_the_same_sound(self):
        for syllable in self.syllables:
            for tone in "12345":
                spelled = morph_syllable(syllable + tone)
                self.assertEqual(
                    read_syllable(spelled),
                    pinyin_to_sound(syllable) + (tone,),
                    f"{syllable}{tone} -> {spelled}",
                )

    def test_sound_tone_and_connector_letters_do_not_overlap(self):
        self.assertFalse(set(SOUND_LETTERS) & set(TONES + "wx"))
        self.assertEqual(len(set(SOUND_LETTERS + TONES + "wx")), 26)

    def test_joined_toned_syllables_read_one_way(self):
        units = all_spellings()
        for word in ["sibanb", "sienb", "phidcaoj", "zyedtingq", "uojmernv"]:
            self.assertEqual(count_readings(word, units), 1, word)

    def test_looser_levels_stay_unambiguous(self):
        for options in [NO_TONE, NO_NEUTRAL, Options(tone=False, buzz=False)]:
            units = all_spellings(options)
            for pinyin in (["xi1", "an1"], ["duo1", "xie4"], ["ta1", "men5"]):
                syllables = [morph_syllable(p, options) for p in pinyin]
                for chunk in join_syllables(syllables, options).split(" "):
                    # A chunk is either one whole syllable or splits one way
                    if chunk not in units:
                        self.assertEqual(count_readings(chunk, units), 1, chunk)
        self.assertEqual(join_syllables(["tuo", "sie"], NO_TONE), "tuo sie")
        self.assertEqual(join_syllables(["si", "an"], NO_TONE), "sian")
        self.assertEqual(join_syllables(["n", "a"], NO_TONE), "n a")


class Syllables(unittest.TestCase):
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
        for pinyin, zhongb in examples.items():
            self.assertEqual(morph_syllable(pinyin), zhongb, pinyin)

    def test_no_buzz_only_drops_the_buzzing_vowel(self):
        self.assertEqual(morph_syllable("zi4", NO_BUZZ), "zq")
        self.assertEqual(morph_syllable("lv3", NO_BUZZ), "lyj")
        self.assertEqual(morph_syllable("ju4", NO_BUZZ), "zyq")

    def test_short_er_simplifies_er_to_r(self):
        self.assertEqual(morph_syllable("de5", SHORT_ER), "trv")
        self.assertEqual(morph_syllable("hen3", SHORT_ER), "hrnj")
        self.assertEqual(morph_syllable("sheng1", SHORT_ER), "shrngb")
        self.assertEqual(morph_syllable("wen4", SHORT_ER), "urnq")
        self.assertEqual(morph_syllable("er4", SHORT_ER), "rrq")
        self.assertEqual(morph_syllable("e4", SHORT_ER), "rq")
        self.assertEqual(morph_syllable("ni3", SHORT_ER), "nij")
        self.assertEqual(morph_word("地", tag="uv", options=SHORT_ER), "trv")

    def test_non_pinyin_is_rejected(self):
        for text in ["ABC", "，", "7", "的"]:
            self.assertIsNone(morph_syllable(text))


class CharacterRanks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = lexicon.load_groups()
        cls.ranks = lexicon.load_ranks()

    def test_suffix_and_rank_convert_both_ways(self):
        self.assertEqual(
            [lexicon.rank_to_suffix(r) for r in (0, 1, 5, 6, 30, 31)],
            ["", "b", "v", "bb", "vv", "bbb"],
        )
        for rank in range(800):
            self.assertEqual(
                lexicon.suffix_to_rank(lexicon.rank_to_suffix(rank)), rank
            )

    def test_word_splits_into_syllables_and_ranks(self):
        self.assertEqual(lexicon.split_word("thab"), [("thab", 0)])
        self.assertEqual(
            lexicon.split_word("thabbmernv"), [("thab", 1), ("mernv", 0)]
        )
        self.assertEqual(
            lexicon.split_word("sheuqbbiiq"), [("sheuq", 6), ("iiq", 0)]
        )
        self.assertIsNone(lexicon.split_word("ABC"))
        self.assertIsNone(lexicon.split_word("thabxmernv"))

    def test_every_syllable_in_the_list_is_valid_zhongb(self):
        for syllable, characters in self.groups.items():
            self.assertIsNotNone(read_syllable(syllable), syllable)
            self.assertEqual(len(set(characters)), len(characters), syllable)

    def test_every_reading_of_every_character_has_a_rank(self):
        for character, reading in all_character_readings():
            syllable = morph_syllable(reading)
            if syllable:
                self.assertIn((character, syllable), self.ranks)

    def test_hand_picked_order(self):
        self.assertEqual(self.groups["thab"][:3], "他她它")
        self.assertEqual(self.groups["terv"][:3], "的地得")

    def test_corrected_readings(self):
        self.assertEqual(morph_word("爠", options=NO_RANK), "cyd")
        self.assertEqual(morph_word("颇", options=NO_RANK), "phuob")
        self.assertEqual(morph_word("砝", options=NO_RANK), "faj")

    def test_reading_depends_on_the_kind_of_word(self):
        plain = Options(rank=False)
        for text, zhongb in {
            "很长": "hernj changd",
            "长大": "zhangjtaq",
            "慢慢地走": "manqmanq terv zouj",
            "土地": "thujtiq",
            "全长": "cyendchangd",
            "看似": "khanqseuq",
            "着实": "zhuodsheud",
            "看著": "khanqzherv",
            "名著": "mingdzhuq",
        }.items():
            self.assertEqual(process_text(text, plain), zhongb, text)

    def test_levels(self):
        self.assertEqual(morph_word("她们"), "thabbmernv")
        self.assertEqual(morph_word("她们", options=NO_RANK), "thabmernv")
        self.assertEqual(morph_word("她们", options=NO_TONE), "thamern")
        # The suffix needs the full spelling in front of it
        self.assertEqual(morph_word("事", options=NO_BUZZ), "shq")


class RoundTrip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reverser = Reverser()

    def assertRoundTrip(self, chinese, zhongb=None):
        converted = process_text(chinese)
        if zhongb is not None:
            self.assertEqual(converted, zhongb)
        self.assertEqual(self.reverser.text(converted), chinese, converted)

    def test_words(self):
        self.assertRoundTrip("他说她的权利和它的权力不一样")
        self.assertRoundTrip("慢慢地走")
        self.assertRoundTrip("赫萝和罗伦斯一起旅行")

    def test_every_listed_mark_has_its_own_spelling(self):
        self.assertEqual(len(set(PUNCTUATION.values())), len(PUNCTUATION))
        for mark in PUNCTUATION.values():
            self.assertTrue(mark.isascii() and not mark.isalnum(), mark)

    def test_punctuation(self):
        self.assertRoundTrip("「你好，世界！」", "[nijhaoj, sheuqjzieq!]")
        self.assertRoundTrip("苹果、香蕉；《书》（一）")
        self.assertRoundTrip("他说：『好。』【注】“引用”‘内’")
        self.assertRoundTrip("真的吗？……嗯——是的。")
        self.assertRoundTrip("罗伦斯·克拉福")

    def test_lines_and_spaces(self):
        self.assertRoundTrip("第一行。\n\n　　第二行。\n")
        self.assertRoundTrip("你好 世界  好")
        self.assertRoundTrip(" 开头有空格 ")

    def test_latin_and_numbers(self):
        self.assertRoundTrip("我有3.5个USB和2个A B")
        self.assertRoundTrip("HELLO WORLD")
        self.assertRoundTrip("我的IPhone和Gmail", "uoj terv IPhone herd Gmail")
        self.assertRoundTrip("3d打印")

    def test_latin_words_get_a_capital_first_letter(self):
        self.assertEqual(process_text("用email和iPhone"), "iongq Email herd IPhone")
        self.assertEqual(
            self.reverser.text(process_text("用email")), "用Email"
        )

    def test_ascii_marks_come_back_as_chinese_marks(self):
        self.assertEqual(self.reverser.text(process_text("好吗?[好]")), "好吗？「好」")

    def test_unreadable_text_is_left_alone(self):
        self.assertEqual(self.reverser.text("ABC xyz 123"), "ABC xyz 123")


if __name__ == "__main__":
    unittest.main()
