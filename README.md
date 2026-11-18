# xhong

A Latin spelling for Mandarin with one rule: **one combination of letters
produces exactly one sound.**

## Letters

| Letters | Job |
|---|---|
| `a c e f g h i k l m n o p r s t u y z` | spell sounds |
| `b d j q v` | tones 1, 2, 3, 4 and neutral; always the last letter of a syllable |
| `x` | joins **related** words into one compound |
| `w` | joins **unrelated** words into a new compound |

Everything else is separated by a space.

## Sounds

Initials (pinyin → xhong):

| b | p | m | f | d | t | n | l | g | k | h |
|---|---|---|---|---|---|---|---|---|---|---|
| `p` | `ph` | `m` | `f` | `t` | `th` | `n` | `l` | `k` | `kh` | `h` |

| j | q | x | zh | ch | sh | r | z | c | s |
|---|---|---|---|---|---|---|---|---|---|
| `z` | `c` | `s` | `zh` | `ch` | `sh` | `r` | `z` | `c` | `s` |

`z c s` are pinyin j q x exactly when the next letter is `i` or `y`.

Vowels that differ from pinyin:

| xhong | Sound | Pinyin | Example |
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

## Usage

```bash
pip install -r requirements.txt
```

```bash
python morpher.py -i text.txt
```

The result is written to `result.txt`. Options:

- `--no-tone` leaves out all tone letters
- `--no-silent` leaves out only the neutral tone letter
- `--no-buzz` leaves out the buzzing vowel `eu`

Without tone letters, syllables can run into each other (`tu` + `o` looks like
`tuo`), so the converter puts a space wherever a joined word could be read two
ways. A run of letters that is a whole syllable is that syllable.

## Words that sound the same

Words with the same sound get the same spelling. `--rank` tells them apart
with a silent suffix after the last tone letter. The most common word of each
group is written plainly; the others get `b`, `d`, `j`, `q`, `v`, then `bb`,
`bd` and so on, in order of how common they are:

| xhong | Word |
|---|---|
| `thab` | 他 |
| `thabb` | 她 |
| `thabd` | 它 |
| `cyendliq` | 权力 |
| `cyendliqb` | 权利 |

Tone letters never spell a sound, so the first one after a syllable is the
tone and any that follow are silent. The sound does not change.

```bash
python morpher.py -i text.txt --rank
```

```bash
python unmorpher.py -i result.txt
```

`unmorpher.py` turns ranked xhong back into Chinese (`reverse.txt`). Words the
dictionary does not know, mostly names, are left in xhong.

The order lives in `lexicon.tsv`, one line per shared spelling. It is frozen:
reordering a line changes how existing words are spelled, so add a new word at
the end of its line. `lexicon_overrides.tsv` holds the hand-picked orders
(的 地 得, 他 她 它) used when the list is rebuilt with
`python lexicon.py build --force`.

## Checking the rule

```bash
python -m unittest test_xhong
```

This converts every Mandarin syllable, reads each spelling back using only the
table, and fails if any spelling could stand for two sounds. It also checks
that every ranked word in `lexicon.tsv` has a spelling of its own.

`letter_analyze.py result.txt` prints the letter frequencies of a converted
text.
