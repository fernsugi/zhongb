# Zhongb

The name is its own spelling: 中 (pinyin zhōng) is `zhongb`, where the final
`b` marks tone 1.

A Latin spelling for Mandarin with one rule: **one combination of letters
produces exactly one sound.**

## Paper

Wong, H. C. S. (2026). *Zhongb: A Phonetically Transparent, Reversible
Romanization of Mandarin Chinese* [Preprint]. Zenodo.
https://doi.org/10.5281/zenodo.18580823

## Letters

| Letters | Job |
|---|---|
| `a c e f g h i k l m n o p r s t u y z` | spell sounds |
| `b d j q v` | tones 1, 2, 3, 4 and neutral; always the last letter of a syllable |
| `x` | joins **related** words into one compound |
| `w` | joins **unrelated** words into a new compound |

Everything else is separated by a space.

## Sounds

Initials (pinyin → zhongb):

| b | p | m | f | d | t | n | l | g | k | h |
|---|---|---|---|---|---|---|---|---|---|---|
| `p` | `ph` | `m` | `f` | `t` | `th` | `n` | `l` | `k` | `kh` | `h` |

| j | q | x | zh | ch | sh | r | z | c | s |
|---|---|---|---|---|---|---|---|---|---|
| `z` | `c` | `s` | `zh` | `ch` | `sh` | `r` | `z` | `c` | `s` |

`z c s` are pinyin j q x exactly when the next letter is `i` or `y`.

Vowels that differ from pinyin:

| zhongb | Sound | Pinyin | Example |
|---|---|---|---|
| `er` | neutral "uh" | e, en, eng | 的 `terv`, 很 `hernj` |
| `err` | | er | 二 `errq` |
| `e` | "eh" | ie, ian, üe, üan | 先 `sienb`, 月 `iyeq` |
| `eu` | buzzing vowel | i in zi ci si zhi chi shi ri | 自 `zeuq`, 是 `sheuq` |
| `y` | ü, always | ü, and u after j q x y | 女 `nyj`, 学 `syed`, 语 `iyj` |
| `uo` | | o after b p m f | 波 `puob`, 佛 `fuod` |

A syllable with no consonant starts with its glide: 一 `iib`, 五 `uuj`,
有 `iouj`, 为 `ueiq`, 问 `uernq`, 鱼 `iyd`.

The full table lives in `const.py`.

## Three levels of writing

Standard zhongb is the dictionary form. Everyday writing can drop parts of it,
the way any language is written more loosely in daily use; the standard form
is always what the shorter ones come from.

| Level | What is written | 她的权利 |
|---|---|---|
| Standard | sound + tone + rank suffix | `thabb terv cyendbliqd` |
| No suffix | sound + tone | `thab terv cyendliq` |
| No tone | sound only | `tha ter cyenli` |

### The rank suffix

Characters with the same sound are spelled the same. The standard form tells
them apart with a silent suffix right after the syllable's tone letter. The
most common character of each sound is written plainly; the others get `b`,
`d`, `j`, `q`, `v`, then `bb`, `bd` and so on, in order of how common they are:

| zhongb | Character |
|---|---|
| `thab` | 他 |
| `thabb` | 她 |
| `thabd` | 它 |
| `sheuq` | 是 |
| `sheuqb` | 市 |
| `sheuqd` | 事 |

Tone letters never spell a sound, so the first one after a syllable is its
tone and any that follow are the suffix. The sound does not change.

Because every syllable then stands for exactly one character, standard zhongb
converts back to Chinese exactly.

The order lives in `lexicon.tsv`, one line per syllable. It is frozen:
reordering a line changes how existing characters are spelled.
`lexicon_overrides.tsv` holds the hand-picked orders (的 地 得, 他 她 它) used
when the list is rebuilt with `python lexicon.py build --force`.

## Usage

```bash
pip install -r requirements.txt
```

```bash
python morpher.py -i text.txt
```

The result is written to `result.txt` in standard zhongb. Options for the
looser levels:

- `--no-rank` leaves out the rank suffix
- `--no-tone` leaves out all tone letters
- `--no-silent` leaves out only the neutral tone letter
- `--no-buzz` leaves out the buzzing vowel `eu`
- `--short-er` simplifies `er` to `r`

The suffix needs the full spelling in front of it, so the last four options
leave it out as well.

Without tone letters, syllables can run into each other (`tu` + `o` looks like
`tuo`), so the converter puts a space wherever a joined word could be read two
ways. A run of letters that is a whole syllable is that syllable.

To turn standard zhongb back into Chinese (written to `reverse.txt`):

```bash
python unmorpher.py -i result.txt
```

## Punctuation and spacing

Each Chinese mark has its own zhongb mark, so punctuation converts back too:

| Chinese | ， | 。 | ！ | ？ | ： | ； | 、 | （ ） | 「 」 | 『 』 | 《 》 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| zhongb | `,` | `.` | `!` | `?` | `:` | `;` | `/` | `( )` | `[ ]` | `{ }` | `< >` |

Any other mark (…, —, ·, 【】, “”) is written as it is. A Latin word
gets a capital first letter (`email` → `Email`) so it cannot be mistaken for
zhongb.

Words are separated by one space; closing marks sit against the word before
them and opening marks against the word after them. Line breaks are kept.

The same ASCII mark in a Chinese text counts as its Chinese twin, so `?`
comes back as `？` and `[` as `「`. A Latin word that started in lower case keeps its
capital first letter.

## Checking the rule

```bash
python -m unittest test_zhongb
```

This converts every Mandarin syllable, reads each spelling back using only the
table, and fails if any spelling could stand for two sounds. It also checks
that every character has a rank and that standard zhongb converts back to
Chinese.

## Checking the readings

zhongb takes its sounds from the pypinyin library, which gets some readings
wrong. Corrections are kept in three places, and the converter applies all of
them:

| Where | What | Made by |
|---|---|---|
| `character_readings.tsv` | characters with a wrong or toneless reading | `check_readings.py`, from Unicode's reading table |
| `word_readings.tsv` | words whose characters take another reading (全长, 着实) | `check_words.py`, from the CC-CEDICT dictionary |
| `READING_OVERRIDES` in `const.py` | single characters read by the kind of word they are (长 as an adjective is cháng) | by hand |

See the top of each script for how to run it. `word_readings.tsv` is derived
from CC-CEDICT and carries its CC BY-SA 4.0 licence.

A character with several readings is listed in `lexicon.tsv` once for each,
so every reading converts back to the same character.

`letter_analyze.py result.txt` prints the letter frequencies of a converted
text.
