# Learn Japanese: chapter files

The "Learn Japanese" part of the site reads its lessons from this folder. Nothing in the page's code has to change to add a chapter.

## Adding a chapter

1. Copy `ch1.json` to `ch2.json` and replace its content with the new chapter. Keep `"id"` equal to the chapter's number (`"2"`).
2. Add one line to `index.json`:

   ```json
   { "id": "2", "file": "ch2.json", "title": "Daily life", "jp": "まいにち" }
   ```

The new chapter gets its own tab, a card on the start page and its own progress, saved with the rest of the person's progress (key `Lj<chapter>.<step>`, for example `Lj2.g1`).

## Chapter file

```json
{
  "id": "1",
  "title": "Meeting people",
  "jp": "はじめまして",
  "romaji": "all",
  "blurb": "One or two sentences shown on the chapter page and the start page.",
  "can": ["Greet people", "Say who you are"],
  "parts": [ ... ]
}
```

`romaji` is optional. `"all"` puts romaji above every kana of the chapter, `"kata"` above the katakana only (a reader can switch it off in Reading options). Leave it out for a chapter without romaji. The page works the romaji out itself (particles は, へ, を read "wa", "e", "o"; long vowels and small っ as written), so lesson text needs no romaji of its own.

`parts` is the path of steps, in the order they are shown. Every part has `id` (letters and digits only, unique in the chapter), `type`, `title`, `sub` (one line under the title) and `min` (minutes, shown on the path).

## Text markup

- `{漢字|かんじ}` is kanji with its reading, shown as furigana (the reader can switch it to kana only, or off).
- `**bold**` is bold.
- Japanese text may contain ordinary spaces between words. The reader can switch the spaces off, and they are removed when a sentence is read aloud.
- English text can use `**bold**` and `{漢字|かんじ}` too.
- `{あ|~a}` forces a romaji note on kana, which is useful for one character on its own ("{し|~shi} is not “si”"). `{は|~}` (nothing after the `~`) means no romaji over it.
- A step can set `"ro": 0` (never show romaji in this step) or `"ro": "lesson"` (show it in the lesson text but not in the questions). Use `"lesson"` for the kana steps, so that the drills cannot be answered by reading the romaji.

## Step types

### `vocab`: a word list

```json
{ "id": "v1", "type": "vocab", "title": "Greetings", "sub": "Say hello", "min": 6,
  "intro": "Optional text above the list.",
  "items": [
    { "g": "Greetings" },
    { "jp": "{私|わたし}", "en": "I, me", "note": "Optional extra line.", "alt": ["optional other accepted readings"] }
  ] }
```

`{ "g": "..." }` starts a group with a heading. Exercises for a word list are made from the words themselves (meaning, typing the word, typing the reading, matching), so a `vocab` step needs no `exercises`. Add `exercises` only for extra questions. Start a word with `〜` for endings (such as `〜さん`): it is left out of the typing questions.

### `grammar`: explanation, examples and exercises

```json
{ "id": "g1", "type": "grammar", "title": "A は B です", "sub": "...", "min": 8,
  "blocks": [
    { "k": "p", "x": "A paragraph." },
    { "k": "h", "x": "A small heading" },
    { "k": "ex", "jp": "{私|わたし}は {学生|がくせい}です。", "en": "I am a student.",
      "gl": [["{私|わたし}", "I"], ["は", "as for..."], ["{学生|がくせい}", "student"], ["です", "am"]],
      "note": "Optional note under the example." },
    { "k": "list", "items": ["One", "Two"] },
    { "k": "tip", "x": "A friendly tip." },
    { "k": "warn", "x": "Something that often goes wrong." },
    { "k": "note", "x": "A note." },
    { "k": "culture", "x": "Something about daily life in Japan." },
    { "k": "table", "head": ["", "Polite", "Plain"], "rows": [["is", "です", "だ"]] }
  ],
  "exercises": [ ... ] }
```

### `dialogue`

```json
{ "id": "d1", "type": "dialogue", "title": "First day", "sub": "...", "min": 6,
  "setting": "One or two sentences that set the scene.",
  "lines": [ { "who": "メイ", "jp": "はじめまして。", "en": "Nice to meet you." } ],
  "notes": [ { "jp": "みなさん", "en": "everyone (polite)" } ],
  "exercises": [ ... ] }
```

Speakers are shown on alternating sides in the order they first speak.

### `reading`: a longer story

```json
{ "id": "r1", "type": "reading", "title": "The class party", "sub": "...", "min": 10,
  "setting": "Intro text.",
  "extra": [ { "jp": "{午後|ごご}", "en": "afternoon" } ],
  "paras": [ { "h": "Today", "s": [ { "jp": "わたしは メイです。", "en": "I am Mei." } ] } ],
  "exercises": [ ... ] }
```

`extra` lists words the story uses that were not taught yet. Each paragraph (`paras`) can have a heading `h`; its sentences `s` are shown run together, and tapping one shows the English. Long stories are welcome: simple sentences are fine, as long as the reader has to read a lot of Japanese.

### `kana`: a step that teaches hiragana or katakana

A `kana` step has `blocks` like a grammar step, with two more block kinds, and `exercises`.

```json
{ "id": "h1", "type": "kana", "title": "Welcome to hiragana", "sub": "The five vowels and the K row", "min": 10, "ro": "lesson",
  "blocks": [
    { "k": "p", "x": "Some text." },
    { "k": "kana", "rows": [ { "l": "K", "n": 5, "c": [["か","ka"],["き","ki"],["く","ku"],["け","ke"],["こ","ko"]] } ] },
    { "k": "words", "items": [ { "jp": "あい", "en": "love" } ] }
  ],
  "exercises": [ ... ] }
```

- `kana` is a chart. Every row has a label `l`, a number of columns `n` and its cells `c` (`[glyph, romaji]`, or `null` for an empty place). A button above the chart covers the romaji so the reader can test themselves.
- `words` is a short list of words the reader can read with the kana they know so far (`jp`, `en`).
- Add `"big": 1` to an exercise to show its kana in a large size (kana drills use it for `mc` and `match`).
- Only use kana that earlier steps taught in the words and the questions of a step.

### `practice` and `test`

`practice` has its own `exercises` (usually a mix of the chapter).

`test` is the end of the chapter. It has a pool of questions of its own in `exercises`, and it never uses the exercises of the other steps, so a learner does not meet the same questions twice. Each run draws `count` questions (default 20) from the pool, in random order:

- `words` of them (default 40% of `count`) are made from the chapter's word lists and are always typed (never multiple choice).
- The rest come from the pool. `mix` says how many to take of each kind first; the kind of a question is its `k` tag. Whatever is left over is filled from the pool at random.
- The learner needs `pass` percent (default 80) right at the first try.

```json
{ "id": "t1", "type": "test", "title": "Chapter test", "sub": "...", "min": 12, "count": 25, "pass": 80,
  "words": 8, "mix": { "ph": 2, "gr": 5, "tr": 4, "nt": 3, "rd": 3 },
  "exercises": [ ... ] }
```

Write the pool with at least twice as many questions of each kind as `mix` asks for, so every run is different. Every question in a test has to make sense on its own: nothing that can only be answered by remembering a story or a dialogue ("What is Tanaka's job?"). A question about a text shows that text on screen with `ctx` (see below).

The `k` tags the end screen groups its score by: `ph` Phrases, `gr` Grammar, `tr` Translation, `nt` Numbers and time, `rd` Reading. Word questions made by the page carry the tag `w` (Words).

## Exercises

Every `exercises` list holds objects with a type `t`. `q` is the instruction, `jp` and `en` are optional text shown under it, `why` is an optional explanation shown after the answer.

| `t` | What it looks like | Fields |
| --- | --- | --- |
| `mc` | Multiple choice | `opts` (list, at least 2, no duplicates), `a` (index of the right one), `jp` / `en` optional. A blank in a sentence is written `＿` (repeat it for a longer blank) |
| `fill` | Type the answer (romaji turns into kana) | `a` (list of accepted answers), `plain: 1` to show kanji without furigana. An answer can be plain kana, or written with `{漢字|かんじ}`: the learner may then type it in kana or in kanji, and a wrong answer is shown with furigana. List every other way of saying it that you accept (with or without 私は, `じゃありません` and `じゃないです`, and so on) |
| `order` | Build a sentence from word tiles | `en` (the sentence in English), `w` (the right tiles, in order), `x` (optional extra tiles that do not belong), `alt` (optional other right orders, each a list) |
| `match` | Match pairs | `pairs` (list of `[jp, en]`, at least 3) |

Other fields every exercise may have:

| Field | What it does |
| --- | --- |
| `why` | An explanation shown after the answer. |
| `hint` | The small line under a typed answer (instead of "Type in romaji. It turns into kana as you type."). Use it when the answer has a trap, for example that the particle は is typed "ha". |
| `ctx` | A list of lines of Japanese (with `{漢字|かんじ}` as usual) shown in a box above the question, for questions about a short text. Use it for every reading question in a test. |
| `k` | The part of the test the question belongs to (see `test`). |

A wrong answer comes back later in the same run. The score is the share answered right at the first try, shown as a percentage. The chapter page shows each step's best score; a step counts as done after its first finished run, and a test only when it reaches the pass mark. In practice, prefer typing and building sentences to multiple choice and matching: a learner can guess a multiple-choice question without knowing the answer.

## What the Review tab takes from a chapter

Nothing has to be added to a chapter for the Review tab. Once a step is finished, the page takes from it:

- every word of a `vocab` step and of the `words` blocks in `kana` steps (not the ones that start with `〜`): the learner types the meaning in English, and the reading in kana when the word has kanji. The English of a word counts as several answers: it is split at commas and semicolons, and a bracket such as `(language)` is accepted with and without. Write the `en` of a word so that a learner who knows it would type one of those parts;
- every kanji in those words: the learner types its meaning, and any on'yomi or kun'yomi;
- every cell of the `kana` charts: the learner chooses the sound of a kana and the kana of a sound (not when two kana share the sound, like じ and ぢ).

Two words with the same spelling and reading are one item, whichever chapter they are in.

## Checklist before adding a chapter

- The file is valid JSON and its `id` matches the line in `index.json`.
- Every `mc` has `a` inside `opts`, and no two options are the same.
- Every `{漢字|よみ}` has both parts, and `**` comes in pairs.
- A test has its own questions: none is a copy of a question in a step, every reading question has its `ctx`, and the pool is at least twice as big as one run needs.
- Words and grammar in a chapter only use what earlier steps or earlier chapters taught (and the story's `extra` list).
- All text is your own writing.
