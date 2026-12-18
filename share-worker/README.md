# KanjiPlus deck share server

A tiny Cloudflare Worker that turns a long mnemonic deck code into a short one, like **7KQ4-M2XB**,
so people can post it in the forum without pasting a huge link.

**You do not need this for sharing to work.** Without it, the site still shares decks as a long link,
a long code or a file. With it, the "Share mnemonics" screen also shows a short code, and
"Import" accepts short codes.

It runs on Cloudflare's free plan, has no server to look after, and stores nothing about people.

## What it does (and does not)

| | |
|---|---|
| Stores | The deck code the site makes (`KP1.…`), under an 8-character id. Nothing else. |
| Reads the deck? | No. It only checks the text looks like a KanjiPlus code and is not too big (about 900 kB). |
| Who can use it | Only the sites in `ALLOWED_ORIGINS` (by default `https://dadagames.github.io`) and `localhost` for testing. |
| Limits | 20 new decks per visitor per hour. Sharing the same code again never counts. |
| Privacy | A visitor's address is hashed and kept for one hour for the limit above. No logs of deck contents, no analytics. |
| How long | A deck is kept for two years after its last upload, then Cloudflare removes it by itself. |

## Set it up (about 10 minutes, no command line)

1. Log in at <https://dash.cloudflare.com>.
2. Open the **KV** page (left menu, under **Storage & databases**) and press **Create instance**.
   Name it `kanjiplus-decks`.
3. Open **Workers & Pages**, press **Create application**, choose **Start with Hello World!** and **Get started**.
   Name it `kanjiplus-share` and press **Deploy** (it deploys a "Hello World" first, that is fine).
4. On the worker's page press **Edit code**, delete what is there, paste the whole of `worker.js` from this
   folder and press **Deploy**.
5. Back on the worker's page open **Settings → Bindings → Add → KV namespace.**
   Variable name: `DECKS` (exactly, capital letters). KV namespace: `kanjiplus-decks`. Then **Deploy**.
6. Open the worker's address in your browser (it looks like `https://kanjiplus-share.YOURNAME.workers.dev`).
   You should see `{"ok":true,"service":"kanjiplus-share"}`.
7. Put that address in `index.html`, in the small script near the top of the page:

   ```html
   window.KANJI_SHARE_URL=window.KANJI_SHARE_URL||'https://kanjiplus-share.YOURNAME.workers.dev';
   ```

   (No slash at the end.) Commit it. From then on the share screen shows short codes.

Cloudflare renames buttons now and then. If one looks different, their own guide has the current wording
(<https://developers.cloudflare.com/kv/get-started/>). Only three things matter: a KV namespace exists, the worker
contains `worker.js`, and the worker has that namespace bound under the variable name `DECKS`.

Optional, under **Settings → Variables and secrets**:

* `ALLOWED_ORIGINS`: the sites allowed to call the worker, comma separated. Add your own domain here if you
  ever move the site. The default is `https://dadagames.github.io`.
* `HOURLY_LIMIT`: new decks per visitor per hour (default 20).

### The command-line way (if you prefer it)

```bash
cd share-worker
npx wrangler login
npx wrangler kv namespace create DECKS      # prints an id: paste it into wrangler.toml
npx wrangler deploy
```

## Try it

```bash
URL=https://kanjiplus-share.YOURNAME.workers.dev

# make a short code (the code must start with KP1. or KP0.)
curl -s -X POST "$URL/decks" -H 'Content-Type: application/json' -d '{"code":"KP1.test"}'
# -> {"id":"XXXXXXXX"}

curl -s "$URL/decks/XXXXXXXX"
# -> {"code":"KP1.test"}
```

Run the tests on your own computer (Node 18 or newer, nothing to install):

```bash
cd share-worker
node --test test.mjs
```

## Good to know

* **Free plan limits.** Cloudflare KV's free plan allows 1,000 writes and 100,000 reads a day. A new deck uses
  two writes, so you can add roughly 500 new decks a day. That is plenty for a forum. If it ever runs short, the
  Workers Paid plan (about $5 a month) lifts the limit.
* **A brand new short code can take up to a minute** to work on the other side of the world, because KV spreads
  its data out slowly. If someone says a code "does not exist", ask them to try again in a minute.
* **Taking a deck down.** In the dashboard open **KV → kanjiplus-decks → View**, find the key `d:` followed by the
  id (for example `d:7KQ4M2XB`) and delete it.
* **If you change the worker.** Edit `worker.js`, run the tests, paste it into the dashboard again (or `npx wrangler deploy`).
* **If it is ever down**, nothing else on the site is affected. People can still share the long link, the long
  code or the file.
