#!/usr/bin/env python3
"""Generates the static site from the data below.

No framework, no runtime templating — this script just writes plain HTML
files into the repo root. Re-run it after editing anything in this file
or in ebird_data.py:

    python3 scripts/build.py

Species/observation data (ebird_data.py) comes from a real eBird export and
is regenerated separately — see scripts/import_ebird.py. Field notes live as
plain-text files in field-notes/*.md — see HOW_TO_WRITE_A_NOTE.md. Bio copy,
gear, and patches are small constants near build_about() in this file.
"""
import json
import os
import re
import shutil
import struct
import sys
from datetime import date
from html import escape

from ebird_data import FAMILIES, PATCHES  # real data; see scripts/import_ebird.py
from photos import PHOTOS, PORTRAIT, HOME_BLOCKS, HOME_EXCLUDE, HOME_HIDE_PHOTOS, HOME_PER_SPECIES, HOME_PINNED, SHARE_IMAGE, TILE_FOCUS  # hand-maintained; see scripts/photos.py

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Everything that goes on the internet is assembled into this one folder, and
# nothing else does. Drag THIS folder to Cloudflare, not the whole website
# folder -- otherwise the build scripts, your raw eBird data file and these
# how-to guides all get published too, and end up downloadable by anyone.
# It is rebuilt from scratch on every run, so never edit anything inside it
# by hand; edits there are wiped without warning.
OUT = os.path.join(ROOT, "upload")

# Source folders copied into the upload folder as-is.
ASSET_DIRS = ["css", "js", "images"]

TODAY = date.today()

# When each photo was taken (ISO date), by filename. The build records a date
# here the first time it sees a new photo, straight from the camera's EXIF
# (before the metadata is stripped), so nobody has to type one in. A null means
# "never knew" -- those sort as oldest and show no date. See photo_date() below.
DATES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_dates.json")
try:
    with open(DATES_FILE, encoding="utf-8") as _f:
        PHOTO_DATES = json.load(_f)
except (OSError, ValueError):
    PHOTO_DATES = {}

# Your site's public address, no trailing slash. This is the ONE line to
# change after your first deploy: swap the placeholder for the real URL
# Cloudflare gives you (something like "https://kyadav.pages.dev", or your own
# domain if you buy one), then run the build again. It feeds the canonical
# links, the link previews, robots.txt and sitemap.xml all at once.
SITE_URL = "https://krishbirding.com"

SITE_NAME = "Krish Yadav"
SITE_TITLE = "Krish Yadav: bird photography"
SITE_DESC = "Bird sightings and notes from Bengaluru, New York, and central Pennsylvania"

# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

SPECIES = []
for family, entries in FAMILIES:
    for slug, name, latin, sightings in entries:
        SPECIES.append({
            "slug": slug, "name": name, "latin": latin, "family": family,
            "sightings": sightings,
            "observations": len(sightings),
            "first_seen": min(int(d[:4]) for d, _, _ in sightings),
            "first_seen_date": min(d for d, _, _ in sightings),
            "last_seen": max(d for d, _, _ in sightings),
        })
SPECIES_BY_SLUG = {s["slug"]: s for s in SPECIES}

# Field notes are personal writing eBird has no equivalent for. Write them as
# plain-text files in field-notes/*.md — see HOW_TO_WRITE_A_NOTE.md for the
# format. Files starting with "_" are ignored (drafts/templates).
def _slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# Field-note photos live in images/notes/ -- the non-bird stuff (mammals,
# flowers, insects, a pond) that has no species page to sit on. A note can
# also point at a bird photo already in images/species/ rather than keeping a
# second copy of it, so both folders are searched, notes first.
NOTE_IMAGE_DIRS = [("notes", os.path.join(ROOT, "images", "notes")),
                   ("species", os.path.join(ROOT, "images", "species"))]


def resolve_note_image(filename):
    """(url, local_path) for a photo named in a field note, or None if there
    is no such file in either images/notes/ or images/species/."""
    for folder, directory in NOTE_IMAGE_DIRS:
        path = os.path.join(directory, filename)
        if os.path.isfile(path):
            return "/images/%s/%s" % (folder, filename), path
    return None


def load_notes():
    notes_dir = os.path.join(ROOT, "field-notes")
    if not os.path.isdir(notes_dir):
        return []
    notes = []
    for fname in sorted(os.listdir(notes_dir)):
        if not fname.endswith(".md") or fname.startswith("_"):
            continue
        path = os.path.join(notes_dir, fname)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        lines = text.split("\n")
        if lines[0].strip() != "---":
            sys_exit_note(fname, "must start with a --- line, then your title/date/etc, then another ---")
        try:
            end = lines.index("---", 1)
        except ValueError:
            sys_exit_note(fname, "has an opening --- but no closing --- after it")
        fields = {}
        for line in lines[1:end]:
            if not line.strip():
                continue
            if ":" not in line:
                sys_exit_note(fname, "this line isn't 'key: value': %r" % line)
            key, _, value = line.partition(":")
            fields[key.strip().lower()] = value.strip()
        for required in ("title", "date", "place"):
            if not fields.get(required):
                sys_exit_note(fname, "missing required field %r" % required)
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", fields["date"]):
            sys_exit_note(fname, "date must look like YYYY-MM-DD, got %r" % fields["date"])

        species = []
        for raw in fields.get("species", "").split(","):
            raw = raw.strip()
            if not raw:
                continue
            slug = raw if raw in SPECIES_BY_SLUG else _slugify(raw)
            species.append(slug)

        body_text = "\n".join(lines[end + 1:]).strip()
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body_text) if p.strip()]

        # A paragraph that is just a [photo: ...] line becomes a picture where
        # it stands, so the writing and the pictures stay in the order they
        # were written in. Everything else is prose.
        blocks, photos = [], []
        for para in paragraphs:
            m = re.match(r"^\[photos?:([^\]]*)\]\s*(.*)$", para, re.DOTALL)
            if not m:
                blocks.append(("p", para))
                continue
            names = [x.strip() for x in m.group(1).split("|") if x.strip()]
            caption = " ".join(m.group(2).split())
            if not names:
                sys_exit_note(fname, "a [photo:] line has no filename in it: %r" % para)
            if len(names) > 2:
                sys_exit_note(fname, "a [photo:] line lists %d files; 1 or 2 (side by side) "
                                     "are supported: %r" % (len(names), para))
            shots = []
            for name in names:
                found = resolve_note_image(name)
                if not found:
                    sys_exit_note(fname, "mentions a photo called %r, but there's no such file "
                                         "in images/notes/ or images/species/" % name)
                url, path = found
                shots.append({"file": name, "url": url, "path": path,
                              "label": _photo_label(name)})
            blocks.append(("fig", {"shots": shots, "caption": caption}))
            photos.extend(shots)

        cover = fields.get("cover", "").strip()
        if cover:
            found = resolve_note_image(cover)
            if not found:
                sys_exit_note(fname, "cover is %r, but there's no such file in "
                                     "images/notes/ or images/species/" % cover)
            url, path = found
            cover_shot = {"file": cover, "url": url, "path": path, "label": _photo_label(cover)}
        else:
            cover_shot = photos[0] if photos else None

        notes.append({
            "slug": fname[:-3],
            "date": fields["date"],
            "place": fields["place"],
            "title": fields["title"],
            "dek": fields.get("dek", ""),
            "species": species,
            "body": blocks,
            "photos": photos,
            "cover": cover_shot,
        })
    return notes


def _photo_label(filename):
    """'white-tailed-deer-3.jpg' -> 'White-tailed deer'. Used as alt text, so
    it stays short and doesn't just repeat the caption underneath."""
    stem = re.sub(r"\.[a-z]+$", "", filename, flags=re.I)
    stem = re.sub(r"-\d+$", "", stem)
    return stem.replace("-", " ").capitalize()


def sys_exit_note(fname, problem):
    sys.exit("field-notes/%s: %s" % (fname, problem))


NOTES = load_notes()
NOTES_BY_SLUG = {n["slug"]: n for n in NOTES}


def tag_name(slug):
    if slug in SPECIES_BY_SLUG:
        return SPECIES_BY_SLUG[slug]["name"]
    return slug.replace("-", " ").title()


TOTAL_SPECIES = len(SPECIES)
TOTAL_OBSERVATIONS = sum(s["observations"] for s in SPECIES)
TOTAL_NOTES = len(NOTES)
# The most recent sighting in the data — what the species list is current "up to".
LAST_OBSERVATION = max(s["last_seen"] for s in SPECIES) if SPECIES else None
# Species added to the life list in the last 30 days (counted back from the day
# the site is built). This counts FIRST sightings -- a bird you saw again
# recently but first logged in May is not new, it is just present. A calendar
# month read 0 on the 1st even after a big trip three days earlier.
NEW_WINDOW_DAYS = 30
NEW_SINCE = date.fromordinal(TODAY.toordinal() - NEW_WINDOW_DAYS).isoformat()
NEW_RECENTLY = sum(1 for s in SPECIES if s["first_seen_date"] > NEW_SINCE)
# The number above is only right on the day the site is built, and the site is
# only built when you upload. So the page also carries the first-sighting dates
# from the last NEW_WINDOW_DAYS days, and js/site.js recounts them against the
# visitor's own date -- the stat stays correct between uploads.
NEW_RECENT_DATES = ",".join(sorted(s["first_seen_date"] for s in SPECIES
                                   if s["first_seen_date"] > NEW_SINCE))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def plural(n, word, suffix="s"):
    """1 outing / 2 outings -- so the notes page never says "1 outings"."""
    return "%d %s%s" % (n, word, "" if n == 1 else suffix)


def fmt_date(iso, fmt="%d %b %Y"):
    y, m, d = (int(x) for x in iso.split("-"))
    return date(y, m, d).strftime(fmt).lstrip("0")


def fmt_date_short(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return date(y, m, d).strftime("%d %b").lstrip("0")


def fmt_date_ordinal(iso):
    """2026-08-29 -> '29th August 2026'."""
    y, m, d = (int(x) for x in iso.split("-"))
    # 11th/12th/13th are the exceptions to the 1st/2nd/3rd pattern.
    suffix = "th" if 11 <= d <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(d % 10, "th")
    return "%d%s %s %d" % (d, suffix, date(y, m, d).strftime("%B"), y)


def family_anchor(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def photo_files(key):
    """All real photo filenames for a slug, featured photo first. [] if none."""
    val = PHOTOS.get(key) if key else None
    if not val:
        return []
    return [val] if isinstance(val, str) else list(val)


def img_url(filename):
    return "/images/species/" + filename if filename else ""


# Which bird each photo file belongs to, for photo_date().
PHOTO_SLUG = {f: slug for slug in PHOTOS for f in photo_files(slug)}

# Every day with an eBird checklist, any bird.
CHECKLIST_DAYS = {d for sp in SPECIES for d, _, _ in sp["sightings"]}


def photo_date(filename):
    """ISO date a photo was taken, or None if that was never known. A photo the
    build hasn't recorded yet counts as taken today -- if it's not in
    photo_dates.json it can only be new.

    A photo from an outing with no eBird checklist (you went out without your
    phone) is dated with that bird's closest eBird sighting instead, so every
    photo date matches a day in the bird's sighting log. photo_dates.json keeps
    the real camera date either way."""
    d = PHOTO_DATES[filename] if filename in PHOTO_DATES else TODAY.isoformat()
    sp = SPECIES_BY_SLUG.get(PHOTO_SLUG.get(filename))
    if d and sp and d not in CHECKLIST_DAYS:
        taken = date.fromisoformat(d)
        # Closest by days; on a tie, the earlier sighting.
        d = min((s for s, _, _ in sp["sightings"]),
                key=lambda s: (abs((date.fromisoformat(s) - taken).days), s))
    return d


def photo_when(filename):
    """The date a photo was taken, written for a caption ('9 Aug 2026'), or '' if
    that was never known. (A species page used to label its first photo with the
    bird's most recent eBird sighting, which is a different day.)"""
    d = photo_date(filename) if filename else None
    return escape(fmt_date(d)) if d else ""


# The homepage is laid out in blocks of nine photos -- six landscape (L) and three
# vertical (P) -- each given as (column, shape) in reading order, for the desktop
# gallery's four columns; photos stack down a column in the order listed.
#
#   block A   column 1: L P    column 2: L P    column 3: L L L    column 4: P L
#   block B   column 1: L P    column 2: L L L  column 3: P L      column 4: P L
#
# B is A turned upside-down and back-to-front, so the verticals sit two-left /
# one-right in A and one-left / two-right in B, and every column ends up about the
# same height. A and B alternate, HOME_BLOCKS of them. (Tablets and phones have 3
# and 2 columns; there the photos just fill the shortest column, in this order.)
HOME_BLOCK_A = [(1, "L"), (2, "L"), (3, "L"), (4, "P"), (1, "P"), (2, "P"), (3, "L"), (4, "L"), (3, "L")]
HOME_BLOCK_B = [(1, "L"), (2, "L"), (3, "P"), (4, "P"), (1, "P"), (2, "L"), (3, "L"), (4, "L"), (2, "L")]


def is_portrait(filename):
    dims = image_pixel_size(os.path.join(ROOT, "images", "species", filename))
    return bool(dims) and dims[1] > dims[0]


def spaced(items):
    """Reorder (slug, filename) pairs so the same bird isn't twice in a row, where
    the list allows it. Used for the vertical photos: two tall shots of one bird
    side by side read as a doubled-up tile."""
    items, out = list(items), []
    while items:
        i = next((k for k, (slug, _) in enumerate(items) if not out or slug != out[-1][0]), 0)
        out.append(items.pop(i))
    return out


def home_gallery_photos():
    """The homepage gallery: (species slug, photo filename, desktop column) in
    reading order. Each landscape slot in the block pattern takes the newest
    landscape photo not shown yet, each vertical slot the newest vertical photo --
    "newest" being when it was taken (photo_date). At most HOME_PER_SPECIES of any
    one bird in each shape -- so a bird can have that many landscape photos AND
    that many vertical ones. HOME_EXCLUDE birds and HOME_HIDE_PHOTOS never appear,
    and only real photos show. If there aren't enough photos of one shape, the spare slots
    take the next-newest photos of the other."""
    slots = []
    for i in range(HOME_BLOCKS):
        slots += HOME_BLOCK_A if i % 2 == 0 else HOME_BLOCK_B
    need = {k: sum(1 for _, kind in slots if kind == k) for k in "LP"}

    order = {slug: i for i, slug in enumerate(PHOTOS)}   # later = added more recently
    candidates = []
    for slug in PHOTOS:
        if slug not in SPECIES_BY_SLUG or slug in HOME_EXCLUDE:
            continue
        for pos, f in enumerate(photo_files(slug)):
            if f not in HOME_HIDE_PHOTOS:
                candidates.append((photo_date(f) or "", order[slug], -pos, slug, f))
    # newest day first; on the same day the more recently added bird first, then
    # that bird's own best-first order
    candidates.sort(reverse=True)
    # HOME_PINNED photos jump the queue, in the order listed: they're chosen first
    # and take the first slots of their shape, nearest the top of the page.
    pin = {f: i for i, f in enumerate(HOME_PINNED)}
    candidates.sort(key=lambda c: pin.get(c[4], len(pin)))

    picked = {"L": [], "P": []}
    per_shape = {}      # (bird, shape) -> how many chosen so far
    for _, _, _, slug, f in candidates:
        kind = "P" if is_portrait(f) else "L"
        if len(picked[kind]) < need[kind] and per_shape.get((slug, kind), 0) < HOME_PER_SPECIES:
            picked[kind].append((slug, f))
            per_shape[(slug, kind)] = per_shape.get((slug, kind), 0) + 1

    spare = []
    deficit = sum(need[k] - len(picked[k]) for k in need)
    if deficit:
        used = {f for k in picked for _, f in picked[k]}
        for _, _, _, slug, f in candidates:
            if len(spare) >= deficit:
                break
            kind = "P" if is_portrait(f) else "L"
            if f not in used and per_shape.get((slug, kind), 0) < HOME_PER_SPECIES:
                spare.append((slug, f))
                per_shape[(slug, kind)] = per_shape.get((slug, kind), 0) + 1

    picked["P"] = spaced(picked["P"])    # no two tall photos of one bird side by side
    queues = {k: iter(picked[k]) for k in picked}
    spare_iter = iter(spare)
    result = []
    for col, kind in slots:
        item = next(queues[kind], None) or next(spare_iter, None)
        if item:
            result.append((item[0], item[1], col))
    return result


def exif_date(im):
    """The date a camera recorded for an open PIL image, as 'YYYY-MM-DD', or None
    if there isn't a sensible one."""
    ex = im.getexif()
    raw = str(ex.get_ifd(0x8769).get(0x9003) or ex.get(0x0132) or "")[:10].replace(":", "-")
    return raw if re.match(r"^(19|20)\d\d-\d\d-\d\d$", raw) else None


def optimize_photos():
    """Auto-shrinks any photo that's bigger than a browser ever needs, in
    place, before the build reads its dimensions. Camera files are often
    15-25MB at 6000+px wide -- this brings them down to a sane web size.
    Only touches .jpg/.jpeg files that are still oversized, so re-running
    this on an already-optimized photo is a fast no-op.

    Needs Pillow (pip3 install Pillow --break-system-packages). If it's
    missing, this prints a note and the build carries on using the photos
    as-is -- it never blocks the build.
    """
    MAX_DIM = 2000        # pixels, longest edge
    MAX_BYTES = 800_000   # recompress even a small-enough photo above this
    QUALITY = 82

    try:
        from PIL import Image, ImageOps
    except ImportError:
        print("Note: Pillow isn't installed, so large photos won't be auto-resized.")
        print("      Run: pip3 install Pillow --break-system-packages")
        return

    filenames = set()
    for val in PHOTOS.values():
        filenames.update([val] if isinstance(val, str) else val)
    paths = [os.path.join(ROOT, "images", "species", f) for f in sorted(filenames)]
    if PORTRAIT:
        paths.append(os.path.join(ROOT, "images", PORTRAIT))
    # Field-note photos come off the same camera and need the same treatment:
    # shrunk to a web size, EXIF rotation baked in, GPS stripped.
    for n in NOTES:
        for shot in n["photos"]:
            paths.append(shot["path"])
        if n["cover"]:
            paths.append(n["cover"]["path"])
    paths = sorted(set(paths))
    species_paths = {os.path.join(ROOT, "images", "species", f) for f in filenames}
    new_dates = 0

    for path in paths:
        if not os.path.isfile(path):
            continue
        if os.path.splitext(path)[1].lower() not in (".jpg", ".jpeg"):
            continue  # leave other formats alone -- convert to .jpg by hand if huge
        size = os.path.getsize(path)
        with Image.open(path) as im:
            # First time we've seen this photo: write down when it was taken,
            # from the camera, now -- the save below drops all metadata for good.
            # No camera date (an export that stripped it)? It counts as added today.
            if path in species_paths and os.path.basename(path) not in PHOTO_DATES:
                # A crop is saved without camera data, so it has no date of its
                # own. Counting it as "taken today" would quietly put it at the
                # top of the homepage -- stop and say so instead.
                if "-crop" in os.path.basename(path) and not exif_date(im):
                    sys.exit("\nStopped: %s has no date.\n"
                             "A cropped photo carries no camera date, so its date has to be\n"
                             "written into scripts/photo_dates.json (use the date of the\n"
                             "photo it was cropped from). Nothing was built or changed."
                             % os.path.basename(path))
                PHOTO_DATES[os.path.basename(path)] = exif_date(im) or TODAY.isoformat()
                new_dates += 1
            # A camera records "this was shot in portrait" as an EXIF
            # orientation flag rather than by rotating the pixels. We drop EXIF
            # below to keep GPS out of the published files, so the rotation has
            # to be baked into the pixels first -- otherwise portrait shots go
            # out sideways. This is worth doing even for a photo that is
            # already small enough to skip resizing.
            needs_turning = im.getexif().get(0x0112, 1) not in (1, None)
            w, h = im.size
            if max(w, h) <= MAX_DIM and size <= MAX_BYTES and not needs_turning:
                continue
            # Already through here once (right size, metadata gone) but still a
            # little over MAX_BYTES -- a busy scene can be. Leave it: saving it
            # again on every build would only wear the quality down.
            if max(w, h) <= MAX_DIM and not im.getexif():
                continue
            im = ImageOps.exif_transpose(im).convert("RGB")
            w, h = im.size  # exif_transpose may have swapped these
            if max(w, h) > MAX_DIM:
                scale = MAX_DIM / max(w, h)
                im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
            # Saving without passing exif= drops the camera metadata, which is
            # what we want: it keeps any GPS coordinates out of the published
            # files. Dates on the site come from the eBird checklist instead.
            im.save(path, "JPEG", quality=QUALITY, optimize=True)
        new_size = os.path.getsize(path)
        print("Optimized %s: %.1fMB -> %.0fKB" % (
            os.path.relpath(path, ROOT), size / 1_000_000, new_size / 1000))

    if new_dates:
        with open(DATES_FILE, "w", encoding="utf-8") as f:
            json.dump(PHOTO_DATES, f, indent=1, sort_keys=True)
            f.write("\n")
        print("Recorded the date taken for %d new photo(s) in scripts/photo_dates.json" % new_dates)


def image_pixel_size(path):
    """(width, height) read straight from the file header — JPEG/PNG/GIF/WEBP,
    no Pillow needed. Returns None if the format isn't recognized."""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:6] in (b"GIF87a", b"GIF89a"):
                return struct.unpack("<HH", head[6:10])
            if head[:2] == b"\xff\xd8":  # JPEG
                f.seek(2)
                while True:
                    marker = f.read(2)
                    if len(marker) < 2 or marker[0] != 0xFF:
                        return None
                    if marker[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        f.read(3)
                        h, w = struct.unpack(">HH", f.read(4))
                        return w, h
                    seg_len = struct.unpack(">H", f.read(2))[0]
                    f.seek(seg_len - 2, 1)
            if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
                chunk = head[12:16]
                if chunk == b"VP8 ":
                    f.seek(26)
                    w, h = struct.unpack("<HH", f.read(4))
                    return w & 0x3FFF, h & 0x3FFF
                if chunk == b"VP8L":
                    f.seek(21)
                    b0, b1, b2, b3 = f.read(4)
                    w = 1 + (((b1 & 0x3F) << 8) | b0)
                    h = 1 + (((b3 & 0xF) << 10) | (b2 << 2) | (b1 >> 6))
                    return w, h
                if chunk == b"VP8X":
                    f.seek(24)
                    d = f.read(6)
                    w = 1 + (d[0] | (d[1] << 8) | (d[2] << 16))
                    h = 1 + (d[3] | (d[4] << 8) | (d[5] << 16))
                    return w, h
    except (OSError, struct.error):
        return None
    return None


_DIM_CACHE = {}


def dims_attr(local_path):
    """' width=".." height=".."' for a real file, so the browser reserves the
    right box before the image loads — no layout jump once it does. Empty
    string if the file's missing or an unrecognized format."""
    if local_path not in _DIM_CACHE:
        dims = image_pixel_size(local_path) if os.path.isfile(local_path) else None
        _DIM_CACHE[local_path] = ' width="%d" height="%d"' % dims if dims else ""
    return _DIM_CACHE[local_path]


def photo_img(label, filename, aria_hidden=True, style=""):
    alt = "" if aria_hidden else escape(label, True)
    local_path = os.path.join(ROOT, "images", "species", filename)
    return '<div class="photo has-photo"><img src="%s" alt="%s"%s%s loading="lazy"></div>' % (
        escape(img_url(filename), True), alt, dims_attr(local_path), style)


def photo(label, key=None, aria_hidden=True):
    files = photo_files(key)
    if files:
        return photo_img(label, files[0], aria_hidden)
    extra = ' aria-hidden="true"' if aria_hidden else ""
    return '<div class="photo" data-label="%s"%s></div>' % (escape(label, quote=True), extra)


WRITTEN = set()

HOME_CHIPS = 5        # how many family chips the homepage "Browse" row shows

# The Species page shows every bird's main photo as a small tile, and the
# homepage shows its 18 photos small too. Loading the full 2000px photo for
# each one made those pages about 20MB and 6MB, so the build makes a small
# copy of each of those photos. They are made straight into
# the upload folder (images/thumbs/) -- your own images/ folder never sees
# them -- and only remade when the photo itself changes.
THUMB_WIDTH = 640     # pixels; a tile is at most ~270 wide, doubled for sharp screens
THUMB_QUALITY = 80


def thumb_for(filename):
    """Make (if needed) the small tile copy of a species photo. Returns
    (url, local_path), or None if it can't be made -- no Pillow, or not a
    photo Pillow can read -- in which case the tile uses the full photo."""
    src = os.path.join(ROOT, "images", "species", filename)
    name = os.path.splitext(filename)[0] + ".jpg"
    dst = os.path.join(OUT, "images", "thumbs", name)
    try:
        if not os.path.isfile(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            from PIL import Image
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with Image.open(src) as im:
                im = im.convert("RGB")
                w, h = im.size
                if w > THUMB_WIDTH:
                    im = im.resize((THUMB_WIDTH, round(h * THUMB_WIDTH / w)), Image.LANCZOS)
                im.save(dst, "JPEG", quality=THUMB_QUALITY, optimize=True, progressive=True)
    except (ImportError, OSError):
        return None
    WRITTEN.add(os.path.normpath(dst))
    return "/images/thumbs/" + name, dst


def tile_img(label, filename, aria_hidden=True, style=""):
    """photo_img(), but showing the small preview copy -- for the homepage
    gallery and the Species page tiles, where photos are shown small. The
    full-screen view still opens the full photo."""
    thumb = thumb_for(filename)
    if not thumb:
        return photo_img(label, filename, aria_hidden, style)
    alt = "" if aria_hidden else escape(label, True)
    return '<div class="photo has-photo"><img src="%s" alt="%s"%s%s loading="lazy"></div>' % (
        escape(thumb[0], True), alt, dims_attr(thumb[1]), style)


def size_data(filename):
    """' data-w=".." data-h=".."' -- a photo's full size, so the full-screen view
    can open at the right shape before the file has arrived (js/site.js)."""
    dims = image_pixel_size(os.path.join(ROOT, "images", "species", filename))
    return ' data-w="%d" data-h="%d"' % dims if dims else ""


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    WRITTEN.add(os.path.normpath(full))


def stage_root_icon():
    """Put a copy of the icon at /favicon.ico, the site root.

    Browsers ask for /favicon.ico on their own, whatever the <link> tags say,
    so without this every visit spends a request on a 404. It is the same
    image as images/favicon.ico -- just parked where browsers look first.
    """
    src = os.path.join(ROOT, "images", "favicon.ico")
    if not os.path.isfile(src):
        return
    dst = os.path.join(OUT, "favicon.ico")
    os.makedirs(OUT, exist_ok=True)
    shutil.copy2(src, dst)
    WRITTEN.add(os.path.normpath(dst))


def stage_assets():
    """Copy css/, js/ and images/ into the upload folder.

    Only the file types the site actually serves are copied, so stray things
    that end up in those folders -- .DS_Store, a stashed RAW file, an editor
    backup -- don't get published along with everything else.
    """
    allowed = {".css", ".js", ".svg", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".ico", ".avif"}
    copied = 0
    for d in ASSET_DIRS:
        src_dir = os.path.join(ROOT, d)
        if not os.path.isdir(src_dir):
            continue
        for dirpath, dirnames, filenames in os.walk(src_dir):
            dirnames[:] = [x for x in dirnames if not x.startswith(".")]
            for fname in filenames:
                if fname.startswith(".") or os.path.splitext(fname)[1].lower() not in allowed:
                    continue
                src = os.path.join(dirpath, fname)
                dst = os.path.join(OUT, os.path.relpath(src, ROOT))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                WRITTEN.add(os.path.normpath(dst))
                copied += 1
    return copied


def prune():
    """Delete anything in the upload folder this build did not just put there.

    Without this, a file sticks around forever once it stops being generated
    -- a bird dropped from the eBird export, a field note renamed or deleted,
    a photo taken out of photos.py. Those leftovers are invisible in the
    site's own navigation but still get uploaded and are still reachable by
    URL, so they have to go. The upload folder is written entirely by this
    script, so anything in it that isn't in WRITTEN is by definition stale.
    """
    removed = []
    if not os.path.isdir(OUT):
        return removed
    for dirpath, dirnames, filenames in os.walk(OUT, topdown=False):
        for fname in sorted(filenames):
            path = os.path.normpath(os.path.join(dirpath, fname))
            if path not in WRITTEN:
                os.remove(path)
                removed.append(os.path.relpath(path, OUT))
        for dname in dirnames:  # tidy up directories left empty by the above
            d = os.path.join(dirpath, dname)
            if not os.listdir(d):
                os.rmdir(d)
    return sorted(removed)


# ---------------------------------------------------------------------------
# Shared shell
# ---------------------------------------------------------------------------

NAV_ITEMS = [("/", "Home"), ("/species.html", "Species"), ("/notes.html", "Blog"), ("/about.html", "About")]

LIGHTBOX_HTML = """
<div class="lightbox" id="lightbox" aria-hidden="true">
  <div class="lightbox-frame">
    <div class="photo" data-label=""><img class="lb-img" alt=""></div>
    <div class="lightbox-meta">
      <div><strong class="lb-name"></strong><div class="lb-when"></div></div>
      <a class="lb-link btn btn-secondary" href="#">View species page</a>
    </div>
    <button class="lightbox-prev" aria-label="Previous">&lsaquo;</button>
    <button class="lightbox-next" aria-label="Next">&rsaquo;</button>
  </div>
  <button class="lightbox-close" aria-label="Close">&times;</button>
</div>
"""

FOOTER_HTML = """
<footer class="site-footer">
  <span class="fine">&copy; %(year)s %(name)s. A life list in progress.</span>
  <nav class="links">
    <a href="mailto:kky5163@psu.edu">Email</a>
    <a href="https://ebird.org/profile/OTY5ODg3OA" rel="noopener">eBird</a>
    <a href="https://www.instagram.com/krishbirding/" rel="noopener">Instagram</a>
  </nav>
</footer>
""" % {"year": TODAY.year, "name": SITE_NAME}


def share_image_tags(filename):
    """og:image tags for a real photo, or nothing at all if there is no photo.

    Never invents an image -- a page with no photograph simply shares without
    one rather than borrowing an unrelated bird's picture.
    """
    if not filename:
        return ""
    return ('<meta property="og:image" content="%s%s">\n'
            '<meta property="og:image:alt" content="Bird photograph by %s">\n'
            % (SITE_URL, img_url(filename), escape(SITE_NAME, True)))


def default_share_image():
    """The photo shown when a link to the site is pasted somewhere.

    SHARE_IMAGE in photos.py pins it to one bird. Without that it drifts to
    whichever photo was added last, so the preview would change under you
    every time a new species got a picture.
    """
    if SHARE_IMAGE:
        files = photo_files(SHARE_IMAGE)
        if files:
            return files[0]
        print("Note: SHARE_IMAGE is %r, which has no photo in PHOTOS." % SHARE_IMAGE)
        print("      Falling back to your most recently added photo.")
    for slug in reversed(list(PHOTOS)):
        files = photo_files(slug)
        if files and slug in SPECIES_BY_SLUG:
            return files[0]
    return None


def page(title, description, active, body, canonical, extra_head="", share_image=False):
    nav_links = "\n    ".join(
        '<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == active else "", label)
        for href, label in NAV_ITEMS
    )
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(){try{if(localStorage.getItem('theme')==='dark')document.documentElement.setAttribute('data-theme','dark');}catch(e){}})();</script>
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(site_url)s%(canonical)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(site_url)s%(canonical)s">
%(og_image)s<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/images/favicon.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;800&amp;display=swap">
<link rel="stylesheet" href="/css/tokens.css">
<link rel="stylesheet" href="/css/site.css">
%(extra_head)s</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <a href="/" class="brand">%(name)s</a>
  <button class="tubelight-toggle" id="theme-toggle" type="button" aria-pressed="false" aria-label="Turn the light off">
    <svg class="tubelight-svg" viewBox="0 0 220 36" aria-hidden="true">
      <defs>
        <!-- Curved glass: bright along the top edge, see-through in the belly,
             catching a little light again at the bottom. Only shows when the
             tube is off; lit, the tube is a flat warm white. -->
        <linearGradient id="tl-glass" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#d5d5d5" stop-opacity=".55"></stop>
          <stop offset=".34" stop-color="#8d8d8d" stop-opacity=".26"></stop>
          <stop offset=".68" stop-color="#4e4e4e" stop-opacity=".34"></stop>
          <stop offset="1" stop-color="#9c9c9c" stop-opacity=".5"></stop>
        </linearGradient>
        <!-- The phosphor foil you can see through an unlit tube, dimmest at
             the ends where the electrodes sit. -->
        <linearGradient id="tl-foil" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stop-color="#4a3d26"></stop>
          <stop offset=".18" stop-color="#8b7548"></stop>
          <stop offset=".5" stop-color="#a08a58"></stop>
          <stop offset=".82" stop-color="#8b7548"></stop>
          <stop offset="1" stop-color="#4a3d26"></stop>
        </linearGradient>
      </defs>
      <rect class="tl-mount" x="25" y="0" width="170" height="3"></rect>
      <rect class="tl-mount" x="28" y="3" width="2" height="10"></rect>
      <rect class="tl-mount" x="190" y="3" width="2" height="10"></rect>
      <ellipse class="tl-glow tl-glow-outer" cx="110" cy="20" rx="104" ry="20"></ellipse>
      <ellipse class="tl-glow tl-glow-inner" cx="110" cy="20" rx="90" ry="14"></ellipse>
      <rect class="tl-cap" x="13" y="13" width="6" height="14"></rect>
      <rect class="tl-cap" x="201" y="13" width="6" height="14"></rect>
      <!-- Butts flush against the caps rather than running under them. The
           glass is translucent in dark mode, so any overlap showed the white
           cap ghosting through it; square ends keep the join clean. -->
      <rect class="tl-tube" x="19" y="13" width="182" height="14"></rect>
      <rect class="tl-foil" x="20" y="17" width="180" height="5"></rect>
      <!-- Sat inboard of the end caps and the two mount stems, so the dots read
           as their own thing rather than smudges on the grey. -->
      <circle class="tl-filament" cx="36" cy="19.5" r="1.7"></circle>
      <circle class="tl-filament" cx="184" cy="19.5" r="1.7"></circle>
      <rect class="tl-shine" x="26" y="15" width="168" height="1.6" rx=".8"></rect>
    </svg>
  </button>
  <button class="nav-toggle" aria-expanded="false" aria-label="Menu"><span></span></button>
  <nav class="site-nav">
    %(nav_links)s
  </nav>
</header>
<main id="main">
%(body)s
</main>
%(footer)s
%(lightbox)s
<script src="/js/site.js"></script>
</body>
</html>
""" % {
        "title": escape(title), "desc": escape(description), "canonical": canonical,
        "site_url": SITE_URL,
        "og_image": share_image_tags(default_share_image() if share_image is False else share_image),
        "extra_head": extra_head, "name": SITE_NAME, "nav_links": nav_links,
        "body": body, "footer": FOOTER_HTML, "lightbox": LIGHTBOX_HTML,
    }


# ---------------------------------------------------------------------------
# Home page
# ---------------------------------------------------------------------------

def build_home():
    # The "Browse" chips: the HOME_CHIPS families with the most photographed
    # species, biggest first (a tie keeps the Species page's shelf order).
    def photographed(entries):
        return sum(1 for slug, *_ in entries if photo_files(slug))
    ranked = sorted(FAMILIES, key=lambda fam: -photographed(fam[1]))
    families_in_nav = [name for name, entries in ranked[:HOME_CHIPS] if photographed(entries)]
    chips = "\n  ".join(
        '<a href="/species.html#%s" class="chip">%s</a>' % (family_anchor(f), f)
        for f in families_in_nav
    )
    chipnav = """
<nav class="chipnav rule wrap-bare">
  <span class="label">Browse</span>
  %s
  <a href="/species.html" class="chip-more">All %d species &rarr;</a>
</nav>""" % (chips, TOTAL_SPECIES)

    gallery_photos = home_gallery_photos()
    if gallery_photos:
        figs = []
        for slug, f, col in gallery_photos:
            sp = SPECIES_BY_SLUG[slug]
            taken = photo_date(f)       # the date this photo was taken; None if never known
            figs.append("""  <figure data-col="%d">
    <div><a class="photo-link" href="/species/%s.html" data-lightbox="home" data-label="%s"
       data-name="%s" data-when="%s" data-img="%s"%s data-href="/species/%s.html">%s</a></div>
    <figcaption><span class="name">%s</span><span class="when">%s</span></figcaption>
  </figure>""" % (col, slug, escape(sp["name"], True), escape(sp["name"]),
                   escape(fmt_date(taken)) if taken else "", escape(img_url(f), True),
                   size_data(f), slug, tile_img(sp["name"], f, aria_hidden=False), escape(sp["name"]),
                   escape(fmt_date_short(taken)) if taken else ""))
        # js/site.js lays these out in equal-width columns: on a four-column desktop
        # each photo goes in the column named by its data-col (that's what makes the
        # block pattern come out exactly); on tablets and phones each goes in
        # whichever column is currently shortest, in this order.
        gallery = '<section class="gallery rule wrap-bare">\n%s\n</section>' % "\n".join(figs)
    else:
        gallery = """
<section class="rule wrap-bare" style="padding:56px 40px;text-align:center;color:color-mix(in srgb, var(--color-text) 55%%, transparent)">
  Photos going up soon &mdash; check back after the first upload.
</section>"""

    latest = sorted(NOTES, key=lambda n: n["date"], reverse=True)[:3]
    note_cards = "\n      ".join("""<a href="/notes/%s.html" style="display:block;color:var(--color-text);border-top:2px solid var(--color-divider);padding-top:14px">
        <div style="font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--color-accent)">%s &middot; %s</div>
        <h3 style="font-size:22px;margin:8px 0 6px">%s</h3>
        <p style="font-size:14px;margin:0;color:color-mix(in srgb, var(--color-text) 62%%, transparent)">%s</p>
      </a>""" % (n["slug"], fmt_date(n["date"]), escape(n["place"]), escape(n["title"]), escape(n["dek"])) for n in latest)

    notes_section = ""
    if NOTES:
        notes_section = """
<section class="rule">
  <div class="wrap" style="padding-top:32px;padding-bottom:32px">
    <div style="display:flex;align-items:baseline;justify-content:space-between;gap:20px;margin-bottom:20px">
      <h2 style="margin:0">Latest from the blog</h2>
      <a href="/notes.html" style="font-size:13px;font-weight:600">All %s &rarr;</a>
    </div>
    <div class="latest-notes">
      %s
    </div>
  </div>
</section>""" % (plural(TOTAL_NOTES, "note"), note_cards)

    body = """
%s
%s
%s""" % (gallery, chipnav, notes_section)

    write("index.html", page(SITE_TITLE, SITE_DESC, "/", body, "/"))


# ---------------------------------------------------------------------------
# Species index
# ---------------------------------------------------------------------------

def shelf_tile(sp):
    """A bird's photo on the Species page. Every tile there is the same shape
    (css/site.css crops to fit), so a tall photo loses its top and bottom;
    TILE_FOCUS in photos.py says which part of it to keep."""
    hero = photo_files(sp["slug"])[0]
    style = ""
    if hero in TILE_FOCUS:
        style = ' style="object-position:50%% %d%%"' % TILE_FOCUS[hero]
    return tile_img(sp["name"], hero, style=style)


def build_species_index():
    head = """
<section class="page-head wrap-bare">
  <div class="kicker">Species</div>
  <h1>Everything I've seen, up to %s.</h1>
  <p>%d species across %d observations. Older pictures clicked on a nikon coolpix 1000, and anything after june &rsquo;26 clicked on %s. All images are slightly compressed .jpegs, and some birds have some cool additional shots visible only on their species tab!</p>
</section>
<section class="stats rule wrap-bare">
  <div class="stat"><div class="stat-num accent">%d</div><div class="stat-label">Species</div></div>
  <div class="stat"><div class="stat-num">%d</div><div class="stat-label">Observations</div></div>
  <div class="stat"><div class="stat-num" data-new-days="%d" data-new-dates="%s">%d</div><div class="stat-label">New in the last 30 days</div></div>
  <div class="stat" style="display:flex;flex-direction:column;justify-content:center;gap:8px">
    <div class="field" style="margin:0"><input class="input" type="search" placeholder="Find a bird&hellip;" aria-label="Find a species" data-species-search></div>
  </div>
</section>""" % (fmt_date_ordinal(LAST_OBSERVATION), TOTAL_SPECIES, TOTAL_OBSERVATIONS,
                 escape(current_gear_phrase()),
                 TOTAL_SPECIES, TOTAL_OBSERVATIONS, NEW_WINDOW_DAYS, NEW_RECENT_DATES, NEW_RECENTLY)

    shelves = []
    for family, entries in FAMILIES:
        fam_species = [SPECIES_BY_SLUG[slug] for slug, *_ in entries]
        fam_observations = sum(s["observations"] for s in fam_species)
        # Only birds with a photo get a tile. The rest stay on their shelf as a
        # single line of links, so every family is still complete and every bird
        # still has a way in -- there are just no empty boxes. (eBird's export
        # can't tell "seen" from "heard", so this says only what's always true.)
        shot = [s for s in fam_species if photo_files(s["slug"])]
        unshot = [s for s in fam_species if not photo_files(s["slug"])]
        row = ""
        if shot:
            items = "\n    ".join("""<a class="shelf-item" href="/species/%s.html" data-name="%s">
      %s
      <div class="sp-name">%s</div>
    </a>""" % (s["slug"], escape(s["name"], True), shelf_tile(s), escape(s["name"]))
                                  for s in shot)
            row = '<div class="shelf-row">\n    %s\n  </div>' % items
        not_yet = ""
        if unshot:
            links = " ".join('<a class="np-item" href="/species/%s.html" data-name="%s">%s</a>' % (
                s["slug"], escape(s["name"], True), escape(s["name"])) for s in unshot)
            not_yet = '<p class="np"><span class="np-label">Not yet photographed:</span> %s</p>' % links
        shelves.append("""<div class="shelf" id="%s">
  <div class="shelf-head">
    <h2>%s <span class="count">%d species &middot; %d observations</span></h2>
  </div>
  %s
  %s
</div>""" % (family_anchor(family), escape(family), len(fam_species), fam_observations, row, not_yet))

    body = """
%s
<section class="wrap" style="padding-top:28px;padding-bottom:28px">
  %s
</section>
""" % (head, "\n".join(shelves))

    write("species.html", page("Species — " + SITE_NAME,
          "%d species logged on eBird across Bengaluru and central Pennsylvania." % TOTAL_SPECIES,
          "/species.html", body, "/species.html"))


# ---------------------------------------------------------------------------
# Species detail
# ---------------------------------------------------------------------------

def build_species_detail():
    family_of = {}
    family_label = {}
    for family, entries in FAMILIES:
        for slug, *_ in entries:
            family_of[slug] = family_anchor(family)
            family_label[slug] = family

    for i, sp in enumerate(SPECIES):
        prev_sp = SPECIES[i - 1] if i > 0 else SPECIES[-1]
        next_sp = SPECIES[(i + 1) % len(SPECIES)]

        log_rows = "\n      ".join("""<div class="log-row">
        <span>%s</span><span>%s</span><span>%d individual%s</span>
      </div>""" % (fmt_date(d), escape(p), n, "" if n == 1 else "s") for d, p, n in sp["sightings"])

        files = photo_files(sp["slug"])
        hero_img = files[0] if files else ""
        hero_label = escape(sp["name"], True)

        # More than one photo: a thumbnail strip under the big photo. Tapping a
        # thumbnail swaps it into the big photo (js/site.js, initSpeciesStrip);
        # tapping the big photo opens the lightbox at whichever one is showing.
        # The thumbnails are what the lightbox pages through (data-lightbox-item),
        # so the big photo only *opens* it (data-lightbox-open). One photo or none
        # needs no strip, and the big photo is its own lightbox entry as before.
        hero_trigger = 'data-lightbox="sp"'
        strip = ""
        if len(files) > 1:
            hero_trigger = 'data-lightbox-open="sp"'
            thumbs = []
            for n, f in enumerate(files):
                w, h = image_pixel_size(os.path.join(ROOT, "images", "species", f)) or (3, 2)
                thumbs.append(
                    '<button type="button" class="sp-thumb%s" aria-label="Show photo %d of %d" aria-pressed="%s" '
                    'data-lightbox-item="sp" data-label="%s" data-name="%s" data-when="%s" data-img="%s" '
                    'data-w="%d" data-h="%d"><img src="%s" alt="" width="%d" height="%d" loading="lazy"></button>' % (
                        " is-active" if n == 0 else "", n + 1, len(files), "true" if n == 0 else "false",
                        escape(sp["name"], True), escape(sp["name"], True), photo_when(f),
                        escape(img_url(f), True), w, h, escape((thumb_for(f) or (img_url(f),))[0], True), w, h))
            strip = '<div class="sp-strip" role="group" aria-label="%s photos">\n    %s\n  </div>' % (
                escape(sp["name"], True), "\n    ".join(thumbs))

        if files:
            hero_html = '<a class="photo-link" href="/species/%s.html" %s data-label="%s" data-name="%s" data-when="%s" data-img="%s"%s>%s</a>\n  %s' % (
                sp["slug"], hero_trigger, hero_label, escape(sp["name"]), photo_when(hero_img),
                escape(img_url(hero_img), True), size_data(hero_img), photo(sp["name"], key=sp["slug"], aria_hidden=False), strip)
        else:
            # No photo yet: a slim note, not a tall empty box.
            hero_html = '<div class="sp-nophoto">Not photographed yet</div>'

        body = """
<div class="wrap" style="padding-top:20px">
  <div class="crumb"><a href="/species.html">Species</a> / <a href="/species.html#%s">%s</a> / %s</div>
</div>
<div class="wrap" style="padding-top:14px;padding-bottom:14px">
  <h1 style="margin:0">%s</h1>
  <div style="font-style:italic;color:color-mix(in srgb, var(--color-text) 55%%, transparent)">%s</div>
  <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap">
    <span class="tag tag-neutral">first seen %d</span>
    <span class="tag tag-accent">%d observation%s</span>
  </div>
</div>
<div class="sp-hero rule" style="padding-bottom:24px">
  %s
</div>
<div class="wrap rule" style="padding-top:20px;padding-bottom:20px">
  <h4>Sighting log</h4>
  <div class="log">
    %s
  </div>
</div>
<div class="sp-nav wrap-bare">
  <a href="/species/%s.html">&lsaquo; %s</a>
  <a href="/species/%s.html">%s &rsaquo;</a>
</div>
""" % (family_of[sp["slug"]], escape(family_label[sp["slug"]]), escape(sp["name"]),
       escape(sp["name"]), escape(sp["latin"]),
       sp["first_seen"], sp["observations"], "" if sp["observations"] == 1 else "s",
       hero_html,
       log_rows,
       prev_sp["slug"], escape(prev_sp["name"]), next_sp["slug"], escape(next_sp["name"]))

        write("species/%s.html" % sp["slug"], page(
            "%s — %s" % (sp["name"], SITE_NAME),
            "%s (%s): %d observations logged across Bengaluru and central Pennsylvania." % (
                sp["name"], sp["latin"], sp["observations"]),
            "/species.html", body, "/species/%s.html" % sp["slug"],
            share_image=hero_img))


# ---------------------------------------------------------------------------
# Field notes index
# ---------------------------------------------------------------------------

def build_notes_index():
    if not NOTES:
        body = """
<section class="page-head wrap-bare">
  <div class="kicker">Blog</div>
  <h1>Blog</h1>
  <p>Nothing written up yet. This is going to pretty much just be a sneaky way
  for me to add photos of things that are not birds, with some text attached.</p>
</section>
"""
        write("notes.html", page("Blog — " + SITE_NAME,
              "Blog — nothing written up yet.", "/notes.html", body, "/notes.html"))
        return

    notes_sorted = sorted(NOTES, key=lambda n: n["date"], reverse=True)
    years = sorted({n["date"][:4] for n in NOTES}, reverse=True)
    places = sorted({n["place"] for n in NOTES})

    year_chips = '<button type="button" class="chip" data-kind="year" data-value="all" aria-pressed="true">All years</button>\n    ' + \
                 "\n    ".join('<button type="button" class="chip" data-kind="year" data-value="%s" aria-pressed="false">%s</button>' % (y, y) for y in years)
    place_chips = '<button type="button" class="chip" data-kind="place" data-value="all" aria-pressed="true">Anywhere</button>\n    ' + \
                  "\n    ".join('<button type="button" class="chip" data-kind="place" data-value="%s" aria-pressed="false">%s</button>' % (escape(p, True), escape(p)) for p in places)

    rows = []
    for n in notes_sorted:
        tags = " ".join('<span class="tag tag-neutral">%s</span>' % escape(tag_name(s)) for s in n["species"][:3])
        if len(n["species"]) > 3:
            tags += ' <span class="tag tag-neutral">+%d</span>' % (len(n["species"]) - 3)
        cover = n["cover"]
        if cover:
            thumb = '<div class="photo has-photo"><img src="%s" alt=""%s loading="lazy"></div>' % (
                escape(cover["url"], True), dims_attr(cover["path"]))
        else:
            thumb = '<div class="photo" data-label="%s" aria-hidden="true"></div>' % escape(n["title"], True)
        rows.append("""<a class="note-row" href="/notes/%s.html" data-year="%s" data-place="%s">
  %s
  <div class="body">
    <div class="when">%s &middot; %s</div>
    <h3>%s</h3>
    <p>%s</p>
    <div class="tags">%s</div>
  </div>
</a>""" % (n["slug"], n["date"][:4], escape(n["place"], True), thumb,
           fmt_date(n["date"]), escape(n["place"]), escape(n["title"]), escape(n["dek"]), tags))

    body = """
<section class="page-head wrap-bare">
  <div class="kicker">Blog</div>
  <h1>Blog</h1>
  <p>%s written up in full, most recent first.</p>
</section>
<div class="rule wrap" style="padding-bottom:16px" data-notes-filters>
  <div class="chipnav" style="padding-left:0;padding-right:0">
    <span class="label">Year</span>
    %s
  </div>
  <div class="chipnav" style="padding-left:0;padding-right:0;padding-top:0">
    <span class="label">Place</span>
    %s
  </div>
</div>
<div class="notes-list wrap-bare">
  %s
</div>
""" % (plural(TOTAL_NOTES, "outing"), year_chips, place_chips, "\n  ".join(rows))

    write("notes.html", page("Blog — " + SITE_NAME,
          "%s, filterable by year and place." % plural(TOTAL_NOTES, "blog post"),
          "/notes.html", body, "/notes.html"))


# ---------------------------------------------------------------------------
# Field note detail
# ---------------------------------------------------------------------------

def build_note_detail():
    notes_sorted = sorted(NOTES, key=lambda n: n["date"], reverse=True)
    for i, n in enumerate(notes_sorted):
        prev_n = notes_sorted[i - 1] if i > 0 else notes_sorted[-1]
        next_n = notes_sorted[(i + 1) % len(notes_sorted)]

        def shot_html(shot):
            return ('<a class="photo-link" href="%s" data-lightbox="note-%s" '
                    'data-name="%s" data-when="%s" data-img="%s">'
                    '<div class="photo has-photo"><img src="%s" alt="%s"%s loading="lazy"></div>'
                    '</a>') % (
                escape(shot["url"], True), n["slug"],
                escape(shot["label"], True), escape(fmt_date(n["date"]), True),
                escape(shot["url"], True), escape(shot["url"], True),
                escape(shot["label"], True), dims_attr(shot["path"]))

        blocks = []
        for kind, item in n["body"]:
            if kind == "p":
                blocks.append("<p>%s</p>" % escape(item))
                continue
            shots, caption = item["shots"], item["caption"]
            cap = "\n  <figcaption>%s</figcaption>" % escape(caption) if caption else ""
            pair = " pair" if len(shots) == 2 else ""
            blocks.append('<figure class="note-figure%s">\n  %s%s\n</figure>' % (
                pair, "\n  ".join(shot_html(s) for s in shots), cap))

        species_tags = " ".join(
            '<a class="tag tag-outline" href="/species/%s.html">%s</a>' % (s, escape(tag_name(s)))
            if s in SPECIES_BY_SLUG else '<span class="tag tag-neutral">%s</span>' % escape(tag_name(s))
            for s in n["species"]
        )
        species_section = ""
        if n["species"]:
            species_section = """
<section class="note-species">
  <h2>Species in this note</h2>
  <div class="tags">%s</div>
</section>""" % species_tags

        body = """
<article>
  <div class="note-head">
    <div class="when">%s &middot; %s</div>
    <h1>%s</h1>
  </div>
  <div class="note-body">
    %s
  </div>
  %s
  <nav class="sp-nav wrap-bare" style="margin-top:12px">
    <a href="/notes/%s.html">&lsaquo; %s</a>
    <a href="/notes/%s.html">%s &rsaquo;</a>
  </nav>
</article>
""" % (fmt_date(n["date"]), escape(n["place"]), escape(n["title"]), "\n    ".join(blocks),
       species_section, prev_n["slug"], escape(prev_n["title"]), next_n["slug"], escape(next_n["title"]))

        write("notes/%s.html" % n["slug"], page(
            "%s — %s" % (n["title"], SITE_NAME), n["dek"], "/notes.html", body, "/notes/%s.html" % n["slug"]))


# ---------------------------------------------------------------------------
# About
# ---------------------------------------------------------------------------

# Add or remove rows freely. Leave a value empty ("") and the row is simply
# left off the page rather than shown as a blank.
GEAR = [("Body", "Sony α6700"), ("Long lens", "Sony FE 200-600mm G OSS"), ("Bins", "Athlon Midas UHD 8x42")]


def current_gear_phrase():
    """"a Sony α6700 with a Sony FE 200-600mm G OSS" — read from GEAR above, so
    the species page sentence updates itself if the kit ever changes."""
    kit = dict(GEAR)
    body, lens = kit.get("Body", "").strip(), kit.get("Long lens", "").strip()
    if body and lens:
        return "a %s with a %s" % (body, lens)
    return "a %s" % (body or lens) if (body or lens) else "my camera"


def patch_label(name):
    """Tidy eBird's raw hotspot naming for display.

    eBird writes sub-areas of a hotspot as "Parent--Child" and tags the
    umbrella entry "(overall)". Readable on eBird, noise on a web page.
    """
    name = name.replace(" (overall)", "")
    return name.replace("--", " \u2014 ")


def build_about():
    patch_rows = "\n      ".join(
        '<div class="kv-row"><span>%s</span><span>%d observation%s</span></div>' % (
            escape(patch_label(p)), v, "" if v == 1 else "s")
        for p, v in PATCHES)
    gear_rows = "\n      ".join(
        '<div class="kv-row"><span>%s</span><span>%s</span></div>' % (escape(g), escape(v))
        for g, v in GEAR if v.strip())
    # The caption describes a real photo, so it only appears when there is
    # one. An empty placeholder box captioned "me at the PSU arboretum" would
    # be describing a picture that does not exist.
    if PORTRAIT:
        portrait = '<div class="photo has-photo"><img src="/images/%s" alt="%s, at the PSU Arboretum"%s loading="lazy"></div>' % (
            escape(PORTRAIT, True), escape(SITE_NAME, True), dims_attr(os.path.join(ROOT, "images", PORTRAIT)))
        caption = "\n    <figcaption>me at the psu arboretum</figcaption>"
    else:
        portrait = photo(SITE_NAME)
        caption = ""

    body = """
<div class="about-grid wrap-bare">
  <figure class="about-portrait">
    %s%s
  </figure>
  <div class="about-copy">
    <h1>avid birder, and reluctant photographer.</h1>
    <p>%d species logged on eBird so far, split between Bengaluru, New York, and Pennsylvania. Species and sightings come from eBird, and photos are going up as soon as I stop being lazy and pop my SD card out of my camera. Feel free to DM me on Instagram, or shoot me an email if you have any questions!</p>
  </div>
</div>
<div class="two-col rule">
  <div>
    <h4>My patches</h4>
    <div class="kv-list">
      %s
    </div>
  </div>
  <div>
    <h4>What I shoot with</h4>
    <div class="kv-list">
      %s
    </div>
  </div>
</div>
<div class="contact rule">
  <h4>Say hello</h4>
  <div class="chips">
    <a class="chip" href="mailto:kky5163@psu.edu">email</a>
    <a class="chip" href="https://ebird.org/profile/OTY5ODg3OA" rel="noopener">eBird</a>
    <a class="chip" href="https://www.instagram.com/krishbirding/" rel="noopener">Instagram</a>
  </div>
</div>
""" % (portrait, caption, TOTAL_SPECIES, patch_rows, gear_rows)

    write("about.html", page("About — " + SITE_NAME,
          "About %s: patches, gear, and how to get in touch." % SITE_NAME, "/about.html", body, "/about.html"))


# ---------------------------------------------------------------------------
# Misc: favicon, robots, sitemap, 404
# ---------------------------------------------------------------------------

# The site's icon is images/favicon.png -- a real file you can swap out. The
# generated placeholder SVG that used to live here is gone; nothing linked it.

ROBOTS_TXT = "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE_URL


def build_misc():
    write("robots.txt", ROBOTS_TXT)

    urls = ["/", "/species.html", "/notes.html", "/about.html"]
    urls += ["/species/%s.html" % s["slug"] for s in SPECIES]
    urls += ["/notes/%s.html" % n["slug"] for n in NOTES]
    # lastmod: the day the site was last built, so search engines know to
    # come back and look again after an update.
    entries = "\n".join("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (SITE_URL, u, TODAY.isoformat())
                         for u in urls)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % entries)

    body = """
<section class="page-head wrap-bare" style="text-align:left">
  <div class="kicker">404</div>
  <h1>Not on this patch.</h1>
  <p>That page doesn't exist &mdash; try the species list or the blog.</p>
  <div style="display:flex;gap:10px;margin-top:16px">
    <a class="btn btn-primary" href="/">Home</a>
    <a class="btn btn-secondary" href="/species.html">Species</a>
    <a class="btn btn-secondary" href="/notes.html">Blog</a>
  </div>
</section>
"""
    write("404.html", page("Page not found — " + SITE_NAME, "This page could not be found.", "", body, "/404.html"))


def main():
    optimize_photos()
    build_home()
    build_species_index()
    build_species_detail()
    build_notes_index()
    build_note_detail()
    build_about()
    build_misc()

    assets = stage_assets()
    stage_root_icon()
    removed = prune()

    top_level = sum(1 for p in WRITTEN
                    if p.endswith(".html") and os.path.dirname(p) == OUT)
    print("Built %s, %s and %s."
          % (plural(len(SPECIES), "species page"), plural(len(NOTES), "note page"),
             plural(top_level, "top-level page")))
    print("Copied %d photos, stylesheets and scripts." % assets)
    if removed:
        print("Removed %d file(s) no longer part of the site:" % len(removed))
        for name in removed:
            print("  - %s" % name)
    print("")
    print("Built into:  %s" % OUT)
    print("To publish: save it in GitHub Desktop (Commit to main), then click Push origin.")
    print("Cloudflare updates krishbirding.com by itself. See HOW_TO_DEPLOY.md.")


if __name__ == "__main__":
    main()
