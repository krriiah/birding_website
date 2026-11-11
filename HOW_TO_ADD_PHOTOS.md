# Adding a photo — the simple version

Two ways to do this. Pick whichever you want, any time:

**Option A (easiest):** Just tell Claude "here's a photo for [bird name]" and hand
over the file. Done — no reading required.

**Option B (do it yourself):** Follow the steps below. It looks long because
every click is spelled out, but it's really just 4 things.

---

## What you need first

- A photo saved somewhere on your Mac (Downloads, Desktop, wherever)
- Two minutes

## Step 1 — Open Terminal

Terminal is the app that lets you type commands instead of clicking. To open it:

1. Press `Cmd + Space` (opens Spotlight search)
2. Type `Terminal`
3. Press `Enter`

A plain window with text will open. That's it, that's Terminal.

## Step 2 — Go to the website folder

Click into the Terminal window and type exactly this, then press `Enter`:

```
cd ~/Desktop/website
```

(`cd` means "go to this folder." You won't see much happen — that's normal.)

## Step 3 — Put your photo in the right place

1. Open Finder
2. Go to **Desktop → website → images → species**
3. Drag your photo file into that folder
4. Rename it something simple: all lowercase, no spaces. Example: `black-kite.jpg`
   (Right-click the file → Rename)

## Step 4 — Tell the site which bird the photo belongs to

Back in Terminal (still in the website folder from Step 2), type this and press `Enter`:

```
open -e scripts/photos.py
```

This opens a small text file in TextEdit. You'll see something like:

```
PHOTOS = {
    # "black-kite": "black-kite.jpg",
}
```

Add your own line between the `{` and `}`. Copy this pattern exactly — the bird's
name here is its **slug**, which is the last part of its page's web address
(e.g. the page `/species/black-kite.html` has the slug `black-kite`):

```
PHOTOS = {
    "black-kite": "black-kite.jpg",
}
```

A few things that matter:
- Keep the quote marks `"` around both the slug and the filename
- Keep the comma `,` at the end of the line
- The filename here must exactly match what you renamed the file to in Step 3

Save with `Cmd + S`, then close the window.

**Adding a photo for a different bird?** Just add another line the same way:

```
PHOTOS = {
    "black-kite": "black-kite.jpg",
    "painted-stork": "painted-stork.jpg",
}
```

**Got more than one photo of the *same* bird?** — a female, a juvenile, or
just another good shot — list them all, in square brackets, separated by
commas. Drop each file into `images/species/` in Step 3 same as before.

```
PHOTOS = {
    "black-kite": ["black-kite-flying.jpg", "black-kite-perched.jpg"],
}
```

The **first** one in the list is the "featured" photo — it's the big photo on
that bird's own page and the one shown on the species page. Every other photo
in the list is a small thumbnail in a row underneath the big photo; click one
to swap it in, and click the big photo to see it full-screen. Want a different
photo to be the featured one? Just reorder the list — whichever filename is
first, wins.

The **home page** is separate. It shows your 18 newest photos, whichever bird
they're of (at most two landscape and two vertical photos of any one bird) — so
you don't need to do anything to get a new photo up there; see Step 5. They're arranged in a fixed pattern: twelve
landscape photos and six vertical ones, with the vertical ones spread out so
the page has some variety. That means the vertical slots are filled by your
newest *vertical* photos, and the landscape slots by your newest landscape
ones. If you ever want one weak photo kept off the home page, add its filename
to `HOME_HIDE_PHOTOS` in `scripts/photos.py`.

## Step 5 — Rebuild the site

Back in Terminal, type this and press `Enter`:

```
python3 scripts/build.py
```

You'll see a few lines starting with `Built 70 species pages...` — that means
it worked. Your photo is now on that bird's page. It will also show up near
the top of the home page, labelled with the date you took it — the build reads
that date from your camera the first time it sees the photo and saves it in
`scripts/photo_dates.json`, so there's nothing for you to type. (If a photo has
no camera date, it counts as taken the day you added it.)

To see it before anyone else does, run `python3 scripts/serve.py` and open
**http://localhost:8765** in your browser. That's a private preview on your
own Mac — it shows exactly what the real site will look like. Press
`Ctrl + C` in Terminal when you're done looking.

## Step 6 — Put it on the actual website

**This is the step that makes it public.** Building only updates the copy on
your Mac — krishbirding.com won't change until you upload.

Follow `HOW_TO_DEPLOY.md`, which is the same three clicks every time:
Cloudflare → your project → **New deployment** → drag the **`upload`** folder
in (the one inside `website`, *not* `website` itself).

---

## Your about-page portrait

Same idea, but simpler — just one photo, one line. Open `scripts/photos.py`
and find this near the bottom:

```
PORTRAIT = None
```

Drop your photo into `images/` (not `images/species/` — that folder's just
for birds), then change that line to the filename:

```
PORTRAIT = "portrait.jpg"
```

Rebuild (`python3 scripts/build.py`), then upload as in Step 6, and it's on
the about page. Set it back to `None` any time to go back to the placeholder,
or just change the filename whenever you want to swap in a different photo.

---

## If something goes wrong

Paste the error text to Claude and ask what happened — most mistakes here are a
missing quote or comma in `photos.py`, and it's a 10-second fix once you can see
the exact error.
