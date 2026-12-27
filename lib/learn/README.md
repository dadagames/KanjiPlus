# Learn Japanese: chapter files

The "Learn Japanese" part of the site reads its lessons from this folder. Nothing in the page's code has to change to add a chapter.

## Adding a chapter

1. Add the chapter file `ch<N>.json` (the format is below). Keep `"id"` equal to the chapter's number (`"9"`).
2. Add one line to `chapters` in `index.json`, and the chapter's id to the `chapters` list of a Part in `vols` (see "Parts" below). A chapter that is in no Part is put at the end of the last Part by the page.

   ```json
   { "id": "9", "file": "ch9.json", "title": "Daily life", "jp": "まいにち", "short": "One line for the card on the Part page.", "steps": 17, "words": 70 }
   ```

   `short`, `steps` and `words` are optional (the page counts steps and words itself once the chapter is loaded, and shows the blurb when there is no `short`).

The chapter appears on the page of its Part and gets its own progress, saved with the rest of the person's progress (key `Lj<chapter>.<step>`, for example `Lj2.g1`).

## Parts

The tab bar of the Learn side is `Start | Part 1 | Review`. A Part is a tab with a page of its own that holds chapters: what the Part is, what you know and can do after it, how a chapter works, the chapters lined up with their progress, and reading that fits. Parts are listed in `vols` in `index.json` (in the code a Part is called a "vol", because the steps of a chapter are already called its parts). To add Part 2, add an entry with a new `id` (`"part2"`, never a number and never `review`) and list its chapters; its tab, its page, the Start page card and the breadcrumbs of its chapters appear by themselves. A chapter and all its steps belong to the tab of their Part.

```json
{
  "v": 2,
  "note": "Shown under the Part cards on the Start page.",
  "chapters": [ { "id": "1", "file": "ch1.json", "title": "…", "jp": "…", "short": "…", "steps": 23, "words": 60 } ],
  "vols": [
    {
      "id": "part1", "name": "Part 1", "title": "From zero to JLPT N5", "jp": "ゼロから はじめよう",
      "short": "One line for the card on the Start page.",
      "chapters": ["1", "2"],
      "blurb": "What the Part is. {words}, {chapters} and {steps} are filled in from the chapters.",
      "know": ["You will know …"],
      "can": ["You will be able to …"],
      "path": [["vocab", "Words", "What this kind of step is"]],
      "pathNote": "A line under the list of step kinds.",
      "reading": {
        "level": 5, "style": "beginner",
        "intro": "…",
        "settings": [["Read", "Stories", "why"]],
        "next": "What to do when this feels easy.",
        "groups": [ { "title": "Short stories", "sub": "…", "picks": [ { "t": "犬のさんぽ", "bg": "Short background, where something is not clear." } ] } ]
      }
    }
  ]
}
```

Only `id`, `name` and `chapters` are required. `reading` is optional: `level` is the JLPT level of the Reading section's stories (5 to 1) and `style` one of its reading styles (`beginner`, `intermediate`, `challenge`). The "Use these settings" button sets Reading to Stories, that level and that style. A pick is a story of the Reading section with that level, found by its plain title `t` (a title that is not found is left out); `bg` is an optional short background shown under it. `know`, `can`, `path` and `reading.settings` hold plain text, with `**bold**` and `{kanji|reading}` markup allowed.

`index.json` can be edited by hand. Counting the steps and the words of every chapter file is easier with a small script, so the authoring tools build the file from the chapter files and the text of the Parts.

## Chapter file

```json
{
  "id": "1",
  "title": "Meeting people",
  "jp": "はじめまして",
  "romaji": "all",
  "blurb": "One or two sentences shown on the chapter page and the start page.",
  "can": ["Greet people", "Say who you are"],
  "kanji": ["一", "二", "三"],
  "parts": [ ... ]
}
```

`story` (optional) is the chapter's episode of the school year the course follows: `{ "when": "April", "title": "The first class", "cast": ["mei", "ken", "tanaka"], "line": "One or two sentences." }`. The chapter page and the chapter cards show it with the faces of the `cast` (ids from the page's list: mei, ken, john, lisa, min, anna, tanaka, yamada, sato, man, woman, shop, doctor). In a dialogue the speaker's name in `who` (メイ, ケン, ジョン, リサ, ミン, アンナ, せんせい or 先生, さとう, 男の人, みせの 人, いしゃ ...) decides which face is shown. The index copies `when` and `cast` of each chapter, so the Part page can show them before a chapter is loaded.

`kanji` (optional) lists the kanji this chapter introduces, in the order they are taught (see "Kanji in the lessons"). The chapter page and the word steps offer them for the Review tab and for Writing.

`romaji` is optional. `"all"` puts romaji above every kana of the chapter, `"kata"` above the katakana only (a reader can switch it off in Reading options). Leave it out for a chapter without romaji. The page works the romaji out itself (particles は, へ, を read "wa", "e", "o"; long vowels and small っ as written), so lesson text needs no romaji of its own.

`parts` is the path of steps, in the order they are shown. Every part has `id` (letters and digits only, unique in the chapter), `type`, `title`, `sub` (one line under the title) and `min` (minutes, shown on the path).

## Text markup

- `{漢字|かんじ}` is kanji with its reading, shown as furigana (the reader can switch it to kana only, or off).
- `**bold**` is bold.
- Japanese text may contain ordinary spaces between words. The reader can switch the spaces off, and they are removed when a sentence is read aloud.
- English text can use `**bold**` and `{漢字|かんじ}` too.
- `{あ|~a}` forces a romaji note on kana, which is useful for one character on its own ("{し|~shi} is not “si”"). `{は|~}` (nothing after the `~`) means no romaji over it.
- A step can set `"ro": 0` (never show romaji in this step) or `"ro": "lesson"` (show it in the lesson text but not in the questions). Use `"lesson"` for the kana steps, so that the drills cannot be answered by reading the romaji.

## Word help (`gloss.json`)

In scenes, dialogues, stories, example sentences and signs, a reader can tap a word (or point at it with a mouse) to see how it is read and what it means. There is nothing to write for this in a chapter file: the page finds the words itself, from the word list `lib/learn/gloss.json`.

- The list is **generated**: `python3 lib/learn/tools/build_gloss.py` writes it. It takes the words of the word steps, the story word lists and the dialogue notes of every chapter, adds the words, particles, names and counters of `tools/gloss_words.json` and the verb forms, adjective forms and numbers that `tools/forms.py` and `tools/counters.py` make, and keeps the words that the lessons use. Then **raise `LJ_V` in `index.html`**, because browsers keep the file.
- After you write new Japanese lines, run the script. If a line has something that no word explains, it stops and lists it: put the word in the word list of a step (best, the reader meets it there too), or add it to `tools/gloss_words.json`. Entries there are `[reading, meaning, note, first chapter, kanji spelling]` (the last three are optional); a sixth item `"+"` adds the entry next to a word of the same reading from the lists (は the particle next to 歯 the tooth).
- A word shows only the meanings that the reader has met (a sense has a first chapter), and a word written with kanji shows the sense of that kanji. A one-kana particle (は, に, か) shows its particle meaning only, unless it is written with kanji.
- The splitter is the same in the script (`tools/seg.py`) and in the page (`ljWmParse`): the cheapest way to cut a run of Japanese into words of the list, among equal ways the one with the longest first word. If a line is split wrongly, adjust the word list or the cost (`w` in the file) rather than the text.
- The page does not touch how a line is drawn. After drawing, it wraps the words in `<lj-t>` elements. A line whose drawn text is not what was expected is left as it is. Exercises and tests have no word help.
- Readers can switch word help off under Reading options.

## Kanji in the lessons

The lessons teach kanji slowly, and only N5 ones: the ten chapters together introduce all 80 kanji of the usual JLPT N5 list, a few per chapter (14, 13, 11, 10, 8, 14, 8, 0, 1 and 1). The Part 1 page shows all of them in one card, with a button that adds them all to the Review tab and a button that starts the Writing lessons for them, so a chapter's `kanji` list is also what that card is built from. A kanji may appear in a chapter only if it was introduced in that chapter or an earlier one (the `kanji` list of each chapter). Every other word is written in hiragana, the way Genki does, even when the word has a common kanji: so *ちがいます*, *げつようび*, *わたし* and *あたらしい* stay in hiragana and a learner does not meet 違, 曜, 私 or 新 before the chapter that introduces them. Kanji that are not N5 are never used in a chapter's text, not even with furigana.

- Write kanji with furigana as usual (`{日本|にほん}`). A kanji that is not introduced yet is simply written as its reading.
- When a word loses a kanji, keep the old spelling in `old` on the word, and in `more` on typed questions, so that nothing a learner already knows turns wrong.
- A chapter's `kanji` list is what the cards in the chapter page and in the word steps offer. Each kanji must have stroke data on the Writing page, or the card leaves it out.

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

A word may carry `"old": "{私|わたし}"`, the spelling it had before a kanji was left out (see "Kanji in the lessons"): a learner who types the old spelling is still right, and a review schedule that was started under the old spelling moves to the new one.

An item without `jp` is not a word. `{ "g": "Heading", "blocks": [ … ] }` starts a group: the heading, then its blocks (`p`, `culture`, `note`, `tip`, `warn`, `mochi`, `scene`, `ex`: the same kinds as in a grammar step), then the words that follow. `{ "blocks": [ … ] }` on its own is a break between two groups of words, for a note, a little scene or a tip from Mochi in the middle of a list. Keep a group to three to six words: a long list is hard to remember, and the notes and scenes between the groups are what make the words stay. Exercises for a word list are made from the words themselves (meaning, typing the word, typing the reading, matching), so a `vocab` step needs `exercises` only for extra questions, such as questions about its scene. Start a word with `〜` for endings (such as `〜さん`): it is left out of the typing questions.

#### Making a word list followable: groups, scenes, examples and clues

A word list is more than twelve words to learn by heart. These fields are all optional, and each one only adds to the step:

```json
{ "id": "v1", "type": "vocab", "title": "Home", "sub": "Rooms and things", "min": 9,
  "intro": "One or two lines of explanation.",
  "scene": { "title": "Where is Mochi?", "setting": "Thursday 31 October, evening, in the house.",
    "lines": [ { "n": "Sato-san looks under the table." },
               { "who": "さとう", "jp": "モチが いません！**台所**にも いません。", "en": "Mochi is not here! He is not in the kitchen either." } ] },
  "apart": [ ["台所", "部屋"] ],
  "items": [
    { "g": "Rooms", "blocks": [ { "k": "p", "x": "A line about this group of words." } ] },
    { "jp": "台所", "en": "kitchen", "ex": { "jp": "台所で ご飯を 作ります。", "en": "I cook in the kitchen." }, "clue": "Optional extra line when the word is opened." },
    { "blocks": [ { "k": "scene", "title": "In the kitchen", "lines": [ { "n": "…" }, { "who": "ケン", "jp": "…", "en": "…" } ] },
                  { "k": "mochi", "x": "A tip from Mochi about the words above." } ] }
  ] }
```

- `scene` is the story of the step: a small episode that uses the step's words in a real situation, shown last, as chat bubbles with the speakers' faces, just like a dialogue (`who` works the same way; a name that is not known gets a grey circle). `title` and `lines` are needed, `setting` is optional. Put the step's words in `**bold**` in `jp`. A line without `who` and `jp` but with `n` is **narration**: a sentence of English between the bubbles that says where we are, who comes in and what happens. A reader who is still learning cannot follow bare lines like すみません / こちらこそ / ありがとう, so a scene has narration at every change of place or time and a reason for every line. A scene may be long (15 to 25 lines): the longer it is, the more it repeats the words. It may use only grammar and words that the learner has met so far, and every speaker must keep to the facts of the story (ages, countries, majors) that other steps state.
- Little scenes inside the `blocks` of a group work the same way. They show the words of that group in use, right under the words, and they may happen on any day of the story; the step's own `scene` is the one that moves the story forward.
- `mochi` blocks (a tip from Mochi the cat) go inside a group, where they say how to remember the words above. The old step field `tip` is still shown after the list, but new steps do not use it.
- Word cards have no pictures. An old `pic` field is ignored; do not add it.
- `ex` is an example sentence `{ "jp": "...", "en": "..." }`. It has to contain the word's `jp` exactly once, spelled the same way (a verb in the same ます form as in the list; a word that starts with `〜` is the exception). Words with an example or a clue open when a learner taps them (or presses Enter or Space on them), and the list stays a plain list for a word without either.
- `clue` is one short line that helps to remember or place the word: how it is built, a word that it hides in, or a small thing about life in Japan. Avoid claims that can go out of date.
- With `ex`, the practice of the step (and the test) also asks **gap questions**: the sentence with the word taken out (written `＿＿＿`), and the learner types the missing word. Most questions for words with an example are made this way, and each example is used once per practice set. A gap question is always typed, never multiple choice, and after a wrong answer it shows the whole sentence.
- Typed questions must be fair. A learner who knows the word must never be marked wrong, and the question must say which answer it wants:
  - `ask`: the question for this word, in place of "Type “…” in Japanese." Use it when the English alone fits two words (“Excuse me” and “I’m sorry”, “How do you do?” and “Pleased to meet you”): say the situation in it, for example “You have just told someone your name. Which words do you add?”.
  - `alt`: other answers that count as this word itself (for example どうぞよろしくおねがいします for どうぞよろしく).
  - `ok`: `[ { "a": ["よろしく"], "note": "Also right. …" } ]`, answers that are right too, with a note that is shown after a right answer. The casual form of a polite word (ございます, です and ます endings left off) is accepted automatically, with a note.
  - `near` and `hint`: as in the exercise fields below; `hint` is also shown with the generated typed questions.
  - two words with almost the same English must not stand in for each other: give each a different `ask`, and list them in the step's `apart` (lists of words, spelled as in `jp` without readings), so that they are never offered together as choices in a multiple-choice or matching question.
- Keep to the kanji rule above in every one of these fields: a kanji that is not introduced yet is written as its reading, in `{漢字|よみ}` form or in kana.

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
    { "k": "table", "head": ["", "Polite", "Plain"], "rows": [["is", "です", "だ"]] },
    { "k": "scene", "title": "At the door", "setting": "Optional line that sets the scene.",
      "lines": [ { "who": "ケン", "jp": "ただいま。", "en": "I am home." } ] },
    { "k": "chat", "title": "A message from Ken", "lines": [ { "who": "ケン", "jp": "{今|いま}、{駅|えき}に いる。", "en": "I am at the station now." } ] },
    { "k": "sign", "jp": "{出口|でぐち}", "en": "Exit.", "where": "In a station", "tone": "green" },
    { "k": "mochi", "x": "A tip from Mochi the cat." }
  ],
  "exercises": [ ... ] }
```

Four blocks make a grammar step livelier, and each one is meant to be useful, not only fun:

- `scene` is a small conversation with the characters' faces, the same bubbles as in a dialogue (tap a line to see the English). Use it to show the pattern in a real situation. `who` works as in a dialogue.
- `chat` is the same thing in a phone frame, for messages between friends. Use it for short, casual sentences.
- `sign` is a real sign as you see it in the street. `tone` is `red`, `blue`, `green`, `yellow` or `white`; `where` is an optional small label such as "On a door". A line break (`\n`) in `jp` starts a new line on the board, so a longer sign can be laid out like a real one. Only use signs that exist and are really written that way.
- `mochi` is a tip from Mochi the cat, the same box that a word list has.

The text of all four follows the kanji rule above, like every other text.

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
- Every `kana` step shows a card at the bottom, "Write these hiragana" (or katakana), that opens the Writing page's lessons for the kana of that step. The kana are taken from the charts of the step: the single kana of every `kana` block (a chart of 8 or more rows made only of single kana is a review chart and is skipped), and the small kana (ゃ ゅ ょ ァ ィ and so on) inside combined sounds such as きゃ. Add `"write": "っ"` to the step for kana that are taught in the text and not in a chart (a string of kana, in any order). The stroke data is in `index.html` (`KWK`), for every hiragana and katakana, the voiced and p-sounds, the small kana and ー. A step with no kana to write shows no card.
- Only use kana that earlier steps taught in the words and the questions of a step.
- Spread the `kana` steps through the chapter, between the word and grammar steps, so that no more than a few characters arrive at a time and a learner never has a whole block of kana to get through at the end; keep at least one other step between two `kana` steps. A kana step may only use words that are taught before it or that the learner can read with the kana taught so far. The steps are done in the order of `parts`, and progress is saved under each step's `id`, so the order can change without losing anything.

### `kanji`: a step on the kanji of the chapter

A chapter that introduces four or more kanji (ch1 to ch7) gets one `kanji` step, placed once the learner has met the kanji in the words. A chapter with one to three kanji gets none: they are covered by the words. A `kanji` step has `blocks` like a grammar step, with one more block kind, `kj`, and `exercises`.

```json
{ "id": "j1", "type": "kanji", "title": "Your first kanji", "sub": "The 14 kanji of this chapter, one by one", "min": 12,
  "blocks": [
    { "k": "p", "x": "An introduction." },
    { "k": "h", "x": "The numbers" },
    { "k": "kj", "c": "四", "m": "four", "on": "シ", "kun": "よん・よ-", "x": "How to remember it.",
      "w": [ { "jp": "{四|よん}", "en": "4" } ] }
  ],
  "exercises": [ ... ] }
```

- `kj` is one kanji: `c` the character, `m` its meaning, `on` and `kun` the readings (either may be left out), `x` the story that helps to remember it and `w` the words of this chapter that use it. Every kanji of the chapter's `kanji` list is shown once, grouped by headings.
- The questions ask for the meaning (both ways), the reading of numbers and words, and a match. Show a bare kanji in a question with `"jp": "{四|よん}", "plain": 1, "big": 1` (the reading in the markup is only for the checks; `plain` hides it). Accept every common reading of the number or word in `a`.
- Like a word step, a `kanji` step ends with the card that adds its kanji to the learner's review and to the Writing page. Add `"kanji": ["一", "二"]` to the step to add only some of the chapter's kanji.

### `practice` and `test`

`practice` has its own `exercises` (usually a mix of the chapter).

`test` is the end of the chapter. It has a pool of questions of its own in `exercises`, and it never uses the exercises of the other steps, so a learner does not meet the same questions twice. Each run draws `count` questions (default 20) from the pool, in random order:

- `words` of them (default 40% of `count`) are made from the chapter's word lists and are always typed (never multiple choice).
- The rest come from the pool. `mix` says how many to take of each kind first; the kind of a question is its `k` tag. Whatever is left over is filled from the pool at random.
- The page remembers which questions a learner was asked (a short list of fingerprints in the test's progress record) and draws the ones asked least recently first. A pool therefore has to be big: a run takes 17 questions from the pool (25 minus 8 words), and a pool of 120 questions gives about seven runs without a single repeat. Aim for at least 16 `ph`, 34 `gr`, 28 `tr`, 24 `nt` and 18 `rd` questions for the `mix` below.
- The learner needs `pass` percent (default 80) right.

```json
{ "id": "t1", "type": "test", "title": "Chapter test", "sub": "...", "min": 12, "count": 25, "pass": 80,
  "words": 8, "mix": { "ph": 2, "gr": 5, "tr": 4, "nt": 3, "rd": 3 },
  "exercises": [ ... ] }
```

How a test run goes: there is no help (no romaji and no English on tap), every question is asked **once**, and a bar shows green for every right answer and red for every wrong one. When the bar is full the score is final and saved. Then the learner can go over the questions they missed (revision) or skip that; revision never changes the score. A test never shows romaji over kana the learner has learnt. A chapter with `"romaji": "all"` keeps the romaji over katakana only in its test, because katakana is taught in the next chapter.

Every question in a test has to make sense on its own: nothing that can only be answered by remembering a story or a dialogue ("What is Tanaka's job?"). A question about a text shows that text on screen with `ctx` (see below). Do not put hints in a test question that give the answer away; `hint` is for how to type (the particle は is typed "ha"), and `why` is only shown after the answer.

A typed answer that is wrong gets one more chance when it is worth it: the learner is asked to check it (and can fix it or hand it in as it is) when it is a letter or two off the right answer (no tolerance up to 3 letters, one slip for 4 to 6, two for 7 or more), when it is the casual form of a polite answer (`ありがとう` for `ありがとうございます`, `じゃない` for `じゃありません`), or when it matches a `near` entry (see below). The learner can type katakana with capital letters or the ア button; answers are compared without telling hiragana and katakana apart, so write answers in hiragana (or kanji with its reading) and the katakana spelling is accepted too.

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
| `more` | Extra accepted answers for a typed question, in the same form as `a`. Use it for the spelling a word had before a kanji was left out of the chapter, so that a learner who knows the kanji is still right. |
| `ok` | Other right answers, each with a note: `[{ "a": ["よろしく"], "note": "Also right. …" }]`. The learner is marked right and sees the note. Use it for answers that are fine but not the one the lesson teaches (the casual form, a shorter way to say it). |
| `near` | Wrong answers that are worth a second try, for a typed question: `[{ "a": ["ありがとう"], "say": "That is the casual form. Add ございます to make it polite." }]`. If the learner types one of the `a` answers (in kana), the page shows `say` (with the title `title`, default "Use the polite form.") and lets them fix the answer or hand it in as it is. |

In a practice step or a lesson step a wrong answer comes back later in the same run, and the score is the share answered right at the first try, shown as a percentage. In a test every question is asked once and the score is the share of questions answered right (see `test`). The chapter page shows each step's best score; a step counts as done after its first finished run, and a test only when it reaches the pass mark. In practice, prefer typing and building sentences to multiple choice and matching: a learner can guess a multiple-choice question without knowing the answer.

## What the Review tab takes from a chapter

Nothing has to be added to a chapter for the Review tab. Once a step is finished, the page takes from it:

- every word of a `vocab` step and of the `words` blocks in `kana` steps (not the ones that start with `〜`): the learner types the meaning in English, and the reading in kana when the word has kanji. The English of a word counts as several answers: it is split at commas and semicolons, and a bracket such as `(language)` is accepted with and without. Write the `en` of a word so that a learner who knows it would type one of those parts;
- every kanji the learner has added: the chapter page and the word steps show the chapter's `kanji` as tiles, and the learner taps the ones to add (or adds all of them, or starts learning to write them on the Writing page). Nothing is added by itself. The learner types the meaning of a kanji, and any on'yomi or kun'yomi;
- every cell of the `kana` charts, for each script the learner has not switched off: the learner types the sound of a kana, and chooses the kana of a sound (not when two kana share the sound, like じ and ぢ). Writing the kana is a separate choice on the kana steps and the chapter page.

Two words with the same spelling and reading are one item, whichever chapter they are in.

## Checklist before adding a chapter

- The file is valid JSON and its `id` matches the line in `index.json`.
- Every `mc` has `a` inside `opts`, and no two options are the same.
- Every `{漢字|よみ}` has both parts, and `**` comes in pairs.
- A test has its own questions: none is a copy of a question in a step, every reading question has its `ctx`, and the pool is big enough for several runs without repeats (see `test`). Every typed question lists all the natural ways to say it (with or without 私は, with or without さん, `じゃありません` and `じゃないです` and `ではありません`).
- Words and grammar in a chapter only use what earlier steps or earlier chapters taught (and the story's `extra` list).
- All text is your own writing.
