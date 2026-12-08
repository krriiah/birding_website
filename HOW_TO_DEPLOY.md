# Updating the live site

Your site is live at **https://krishbirding.com**, hosted on Cloudflare (a
Worker called **autumn-block-9264**). Since 8 Dec 2026 it publishes itself from
GitHub (the repository **krriiah/birding_website**).

## The whole update process

1. **Claude does the change and the build**, and saves it ("committed").
   (If you ever build yourself: `cd ~/Desktop/website` then
   `python3 scripts/build.py` in Terminal, then save it in GitHub Desktop:
   type a short summary bottom-left and click **Commit to main**.)
2. **You open GitHub Desktop and click Push origin** (top bar).
3. **Cloudflare publishes it by itself** within a minute or two. Refresh
   https://krishbirding.com to see it.

That's it: no dashboard, no dragging folders.

## If something looks wrong

- **Did the push go through?** In GitHub Desktop, the top bar should say
  *Fetch origin* (nothing waiting), not *Push origin*.
- **Did Cloudflare publish it?** dash.cloudflare.com → Workers & Pages →
  autumn-block-9264 → **Deployments**. The newest one should be from your push,
  with a green tick. A red one has a log saying why; send Claude a screenshot.
- **Need the site back to how it was?** Ask Claude: every past version is kept,
  and Claude can put an earlier one back.

## The old way still works in an emergency

dash.cloudflare.com → Workers & Pages → autumn-block-9264 → **New deployment**,
and drag the **`upload`** folder (never the whole `website` folder). The next
push from GitHub replaces it again.
