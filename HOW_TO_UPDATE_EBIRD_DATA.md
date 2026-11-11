# Updating your species list from eBird — the simple version

Whenever you've logged new sightings on eBird and want the site to catch up
(a new species, more checklists at a familiar spot, etc.), here's how.

**Option A (easiest):** Download the export (Step 1 below) and hand the zip
to Claude. Done.

**Option B (do it yourself):** Two commands, no code to write.

---

## Step 1 — Get a fresh export from eBird

1. Go to https://ebird.org/downloadMyData (log in if it asks)
2. Request your data — eBird emails you a download link, usually within a
   few minutes
3. Download the zip and unzip it (double-click it in Finder). You'll get a
   file called `MyEBirdData.csv`

## Step 2 — Run the importer

Open Terminal (`Cmd+Space`, type Terminal), then:

```
cd ~/Desktop/website
python3 scripts/import_ebird.py ~/Downloads/MyEBirdData.csv
```

(If the CSV landed somewhere other than Downloads, use that path instead.)

You'll see something like:

```
Wrote scripts/ebird_data.py: 71 species, 145 observations, 8 locations.
Now run: python3 scripts/build.py
```

## Step 3 — Rebuild the site

```
python3 scripts/build.py
```

That's it — your species pages, observation counts, and "My patches" list
on the about page are all refreshed from the new export.

## Step 4 — Redeploy

Same as any other update: Cloudflare → your project → **New deployment** →
drag the **`upload`** folder in — the one inside `website`, *not* `website`
itself (see `HOW_TO_DEPLOY.md`).

Until you do this, the new data is only on your Mac; krishbirding.com still
shows the old list.

If your export dropped a species you'd previously logged, the build deletes
that bird's page and tells you it did. That's expected — it's what keeps the
site matching your actual eBird data.

---

## If a new species shows up

The importer stops and lists any species it doesn't already know how to
group (e.g. "Belted Kingfisher isn't in any GROUPS list yet") instead of
guessing. Two ways to handle it:

- **Hand the message to Claude** and it'll pick a sensible group and rerun
  it for you.
- **Do it yourself**: open `scripts/import_ebird.py`, find the `GROUPS`
  dictionary near the top, and add the species' exact eBird name to
  whichever existing list fits best (or start a new one). Save, rerun the
  same command from Step 2.

Nothing else about your site's data — photos, field notes, bio, gear — is
touched by this. Only the species/observations/patches, which all come
from eBird in the first place.
