# Updating the live site

Your site is live at **https://krishbirding.com**.

It's hosted on Cloudflare as a **Worker** (not "Pages" — Cloudflare has two
similar products and yours is the Workers one; the Pages instructions you'll
find online won't match your screens). The project is called
**autumn-block-9264**.

No command line needed except the one build command.

---

## The whole update process

Whenever you add photos, refresh your eBird data, or write a field note:

### 1. Rebuild the site

Open Terminal, then:

```
cd ~/Desktop/website
python3 scripts/build.py
```

It prints how many pages it built, then finishes with:

```
Ready to upload:  /Users/krish/Desktop/website/upload
```

If it says it removed some files, that's normal — it deletes pages for birds
or notes that aren't in your data any more, so nothing stale gets uploaded.

### 2. Go to your project

1. Go to **https://dash.cloudflare.com** and log in
2. Left sidebar → **Compute** → **Workers & Pages**
3. Click **autumn-block-9264**

### 3. Upload the new version

1. Click **New deployment** (top right, next to the blue Visit button)
2. In Finder, go to **Desktop → website** and drag the **`upload`** folder
   onto the upload area
   - If it insists on a single file, right-click `upload` in Finder →
     **Compress**, and drag the resulting `upload.zip` instead
3. Confirm/deploy

> **Drag `upload`, not `website`.** The `website` folder also contains the
> build scripts, your raw eBird data file and these guides. Uploading the
> whole thing publishes all of it — anyone could download
> `krishbirding.com/scripts/build.py`. The `upload` folder contains only the
> actual web pages, photos and styles. The build refreshes it every time, so
> it's never out of date.

It replaces the live site within about a minute. Refresh
https://krishbirding.com to see it.

### 4. Check it worked

Open https://krishbirding.com and click around. If you just added a photo,
go find that bird and make sure the photo is there.

Hard-refresh if it looks unchanged: **Cmd + Shift + R**.

---

## If you ever need to redo it from scratch

This is what was done the first time, in case the project ever gets deleted:

1. **Compute** → **Workers & Pages** → **Create**
2. Choose **Upload your static files** (the yellow folder icon at the
   bottom — *not* Connect GitHub, and not the "Looking to deploy Pages?"
   link underneath)
3. Give it any name — it only affects the temporary `*.workers.dev`
   address, which stops mattering once the real domain is attached
4. Drag the `upload` folder in (see the warning above), deploy
5. Attach the domain: in the project, go to the **Domains** tab →
   **Custom domains** → **+** → add both `krishbirding.com` and
   `www.krishbirding.com`

---

## The one setting that matters

Near the top of `scripts/build.py` there's a line:

```
SITE_URL = "https://krishbirding.com"
```

That single line feeds the search-engine tags, the link previews (the
picture that shows when you paste your link into Instagram or iMessage),
`robots.txt` and `sitemap.xml`. It's already correct — you'd only change it
if you ever moved to a different domain.

---

## If a screen doesn't match what's written here

Cloudflare redesigns their dashboard fairly often. If something doesn't look
right, take a screenshot and show it to Claude — don't guess, since guessing
is how the previous version of this guide ended up describing the wrong
product entirely.
