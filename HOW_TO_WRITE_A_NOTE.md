# Writing a field note — the simple version

Same two options as adding a photo:

**Option A (easiest):** Write it anywhere (Notes app, an email to yourself,
whatever) and hand the text to Claude along with the date/place. Done.

**Option B (do it yourself):** It's one plain-text file. No Python, no code.

---

## Step 1 — Copy the example

In Finder, go to **Desktop → website → field-notes**. You'll see a file
called `_example.md`. Duplicate it (right-click → Duplicate), then rename
your copy to something short describing the note, all lowercase, words
separated by hyphens, ending in `.md` — importantly, **no leading
underscore** on your copy. Examples:

```
low-tide-at-bolinas.md
first-swift-of-spring.md
```

(The underscore on `_example.md` tells the site "this is a template, don't
publish it." Drop the underscore and it becomes a real, live note.)

## Step 2 — Fill it in

Open your new file (double-click it, or right-click → Open With → TextEdit).
You'll see this at the top:

```
---
title: A shrike on the fence line
date: 2026-04-03
place: Point Reyes
dek: A songbird with a raptor's habits, and a larder to prove it.
species: loggerhead-shrike
---
```

Replace each value with your own:

- **title** — the headline for the note
- **date** — when it happened, as `YYYY-MM-DD` (e.g. `2026-08-14`)
- **place** — wherever you were
- **dek** — one short sentence, shown under the title on the notes list
- **species** — which birds this note is about. Use the same slug as their
  page URL (e.g. `/species/black-kite.html` → `black-kite`). More than one?
  Separate with commas: `black-kite, painted-stork`. None yet, or not
  species-specific? Just delete the line entirely. Things that aren't birds
  are fine here too (`bonnet-macaque`) — they show as a plain label instead
  of a link, since there's no page to link to.
- **cover** — *optional.* The photo used as the note's thumbnail on the Field
  Notes list. Leave it out and the first photo in the note is used.

Leave the two `---` lines exactly as they are — they mark where the details
end and your writing begins.

## Step 3 — Write the note

Everything below the second `---` is the note itself. Just write normally.
Leave a blank line between paragraphs — that's the only formatting rule.

## Step 3b — Put photos in it

This is the part the notes are really for: pictures of things that aren't
birds, with some writing attached. Nothing that isn't a bird gets a species
page, so a field note is the only place it can live.

**First, put the picture where the site can find it.** In Finder, go to
**Desktop → website → images → notes** and drop your photo in. (If a note
wants a *bird* photo you've already added, you don't need a second copy —
just name it, and the site will find it in `images/species`.)

**Then name it on a line of its own,** wherever you want it to appear:

```
[photo: mongoose-2.jpg] Grizzled grey, low to the ground, entirely unbothered.
```

Everything after the `]` is the caption printed underneath. Don't want a
caption? Leave it off:

```
[photo: mongoose-2.jpg]
```

Two photos side by side — put a `|` between them and use `photos`:

```
[photos: wasp-nest.jpg | ants.jpg] The wasp nest, and the ants' crater.
```

Two is the maximum on one line. The caption sits under the pair.

A few things worth knowing:

- The photo appears **exactly where you put the line**, so you control the
  order of writing and pictures. Put the line between two paragraphs and the
  photo lands between them.
- Leave a blank line above and below the `[photo:]` line, same as a paragraph.
- Big camera files are fine. The build shrinks them for the web and strips
  the location data out, so your photos don't publish where you were standing.
- Get a filename wrong and the build **stops** and tells you which file it
  couldn't find. Nothing breaks; fix the name and run it again.
- **Only put photos in `images/notes` that you're happy to publish.** Every
  image in that folder gets uploaded, whether or not a note actually uses it —
  same as `images/species`. Keep your unsorted shots in Downloads and copy
  across only the ones you've picked.

## Step 4 — Rebuild the site

Open Terminal (`Cmd+Space`, type Terminal), then:

```
cd ~/Desktop/website
python3 scripts/build.py
```

Your note now appears on the Blog page, newest first.

To read it over before anyone else can, run `python3 scripts/serve.py` and
open **http://localhost:8765** — a private preview on your own Mac, showing
exactly what the real site will look like. Press `Ctrl + C` in Terminal when
you're done.

## Step 5 — Put it on the actual website

**This is the step that makes it public.** Building only updates the copy on
your Mac — krishbirding.com won't change until you upload.

Follow `HOW_TO_DEPLOY.md`: Cloudflare → your project → **New deployment** →
drag the **`upload`** folder in (the one inside `website`, *not* `website`
itself).

Worth knowing: the **Blog** link is always in the site's menu. Until
your first note lands, it leads to a page saying nothing's written up yet.
Your first note replaces that with the real list, which gains year and place
filters automatically once you have a few.

---

## If something goes wrong

The build will stop and tell you exactly which file and what's wrong (a
missing field, a badly formatted date, a line that isn't set up right) —
paste that message to Claude and it's a quick fix.
