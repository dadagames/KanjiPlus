# Reader data tools

The reader (word meanings on hover, sentence structure, particle explanations …) shows an analysis of every
sentence of every story. The analysis is **worked out here, ahead of time**, by rules over two open datasets, and is
stored in `index.html` as one JSON block (`<script type="application/json" id="rdData">`).

**When you add or change stories, run this once to refresh that block.** Sentences that are not in the block still
work, they just get the plain reader (furigana and kanji cards, no word meanings or grammar notes).

## Needed once

```bash
pip install fugashi unidic-lite        # splits Japanese into words (UniDic)
python3 tools/reader-data/get_dictionary.py   # JMdict + JMnedict + KANJIDIC2 -> tools/reader-data/work/jamdict.db
```

(Python 3.9 or newer. The dictionary download is about 55 MB from PyPI and unpacks to about 350 MB; it is kept
in `work/`, which git ignores.)

## Refresh the data

```bash
python3 tools/reader-data/build.py
```

It takes about a minute. It extracts the stories from `index.html`, splits the sentences, works out the meanings
and grammar, checks that every sentence was understood (`bad 0`) and writes the result back into `index.html`.
If any sentence fails, `index.html` is left untouched.

## Look at what it says about a sentence

```bash
python3 tools/reader-data/adhoc.py "彼は「ありがとう」と言った。"     # any Japanese text
python3 tools/reader-data/review.py 7 20 c                           # 20 random story sentences (seed 7), compact
python3 tools/reader-data/stats.py                                    # corpus statistics, words without a meaning
```

`adhoc.py` has no English translation to go on, so a few word meanings may differ from the real build, which
also reads the translation to choose between meanings.

## The files

| File | What it does |
|---|---|
| `analyze.py` | The rule engine: words, particles and their jobs, patterns (〜ている, 〜なければならない …), sentence chunks |
| `texts.py` | The explanations shown for particles, forms and chunk labels |
| `jm2.py` | Dictionary lookup (JMdict) with scoring |
| `encode.py` | Turns the analysis into the compact JSON the page reads |
| `extract.py`, `tok.py`, `inject.py`, `build.py`, `get_dictionary.py`, `paths.py` | The build steps |

The explanations are automatic best guesses (rules, not a person reading each sentence), and the reader says so.
To correct a pattern or a wording, edit `analyze.py` / `texts.py`, run `review.py` on a sample, then `build.py`.

## Credits

Word meanings and names come from JMdict, JMnedict and KANJIDIC2 (© Electronic Dictionary Research and Development
Group, CC BY-SA 4.0) via the `jamdict-data` package. Word splitting uses UniDic through `fugashi`. Both are credited
on the page.
