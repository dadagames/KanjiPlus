# Reading usage

KanjiPlus lists the readings of every kanji from most to least used, and for the extra kanji it
marks the **key readings**: the one to three readings that carry most of the real usage (these are
bold in lessons and the kanji sheet, and the sound hints and mnemonics are built on them).
These two scripts produce that data.

## How usage is counted

1. **Words.** `JmdictFurigana.json` gives, for every JMdict word, which kana belongs to which kanji.
   Each word is weighted by how common it is, from JMdict's frequency tags (`nf01..nf48`, `news1/2`,
   `ichi1/2`, `spec1/2`, `gai1/2`): common words count a lot, untagged words almost nothing. The kana
   a kanji takes in a word is matched to one of its on'yomi or kun'yomi (allowing rendaku, sokuon and
   okurigana) and the weight is added to that reading.
2. **Names.** `JmnedictFurigana.json` is used the same way for nanori, one count per name.
3. **Key readings.** A reading is key when its score is at least a quarter of the best reading's
   score (at most three). A reading spelled the same as both an on'yomi and a kun'yomi counts once.
   Old forms (kyujitai) borrow the scores of their modern kanji. A kanji with no word evidence at all
   falls back to name counts, then to its first reading.

## Run it

Download the latest `JmdictFurigana.json` and `JmnedictFurigana.json` from
<https://github.com/Doublevil/JmdictFurigana/releases/latest> and the SQLite file `jamdict.db` of the
`jamdict-data` pip package (uncompress it if it is `.xz`). Then, from this folder:

```
python3 count_usage.py --furigana JmdictFurigana.json --names JmnedictFurigana.json --jamdict-db jamdict.db --out .
python3 pick_keys.py --raw ru_raw.json --out ru_sorted.json
```

`ru_sorted.json` has, per kanji, `on`, `kun_raw` and `nan` already sorted, and `key`. In `index.html`
the sorted lists replace the reading lists inside `window.KRN` and `window.KNEW`, and the key readings
are stored in `window.KRK`. Counting takes about ten seconds.

The data comes from JMdict, JMnedict (EDRDG, CC BY-SA) and JmdictFurigana (Doublevil, CC BY-SA).
The result is automatic, so a few rare kanji may be off.
