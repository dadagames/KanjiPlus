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
  "blurb": "One or two sentences shown on the chapter page and the start page.",
  "can": ["Greet people", "Say who you are"],
  "parts": [ ... ]
}
```

`parts` is the path of steps, in the order they are shown. Every part has `id` (letters and digits only, unique in the chapter), `type`, `title`, `sub` (one line under the title) and `min` (minutes, shown on the path).

## Text markup

- `{漢字|かんじ}` is kanji with its reading, shown as furigana (the reader can switch it to kana only, or off).
- `**bold**` is bold.
- Japanese text may contain ordinary spaces between words. The reader can switch the spaces off, and they are removed when a sentence is read aloud.
- English text can use `**bold**` and `{漢字|かんじ}` too.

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

### `practice` and `test`

`practice` has its own `exercises` (usually a mix of the chapter). `test` has no exercises of its own: it samples `count` questions (default 20) from every step in the chapter (about 40% made from the words, the rest from the written exercises) and needs `pass` percent (default 80) right at the first try.

```json
{ "id": "t1", "type": "test", "title": "Chapter test", "sub": "...", "min": 10, "count": 20, "pass": 80 }
```

## Exercises

Every `exercises` list holds objects with a type `t`. `q` is the instruction, `jp` and `en` are optional text shown under it, `why` is an optional explanation shown after the answer.

| `t` | What it looks like | Fields |
| --- | --- | --- |
| `mc` | Multiple choice | `opts` (list, at least 2, no duplicates), `a` (index of the right one), `jp` / `en` optional. A blank in a sentence is written `＿` (repeat it for a longer blank) |
| `fill` | Type the answer (romaji turns into kana) | `a` (list of accepted answers, kana or kanji), `plain: 1` to show kanji without furigana |
| `order` | Build a sentence from word tiles | `en` (the sentence in English), `w` (the right tiles, in order), `x` (optional extra tiles that do not belong), `alt` (optional other right orders, each a list) |
| `match` | Match pairs | `pairs` (list of `[jp, en]`, at least 3) |

A wrong answer comes back later in the same run. The score is the share answered right at the first try. 90% or more is three stars, 70% or more is two, anything else (when finished) is one.

## Checklist before adding a chapter

- The file is valid JSON and its `id` matches the line in `index.json`.
- Every `mc` has `a` inside `opts`, and no two options are the same.
- Every `{漢字|よみ}` has both parts, and `**` comes in pairs.
- Words and grammar in a chapter only use what earlier steps or earlier chapters taught (and the story's `extra` list).
- All text is your own writing.
