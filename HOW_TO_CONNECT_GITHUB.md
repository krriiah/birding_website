# Connecting the site to GitHub — one-time setup

After this, publishing the site takes one click: Claude saves the change, you
press **Push origin** in the GitHub Desktop app, and Cloudflare updates
krishbirding.com by itself within a minute or two. No more dragging the `upload`
folder.

There are three parts. Parts 1 and 2 are yours because they're sign-ins; tell
Claude after each one.

---

## Part 1 — GitHub Desktop: sign in and publish (about 5 minutes)

(An earlier version of this guide used GitHub's Terminal tool. Its Mac installer
isn't signed by GitHub, so macOS rightly refuses to open it. Skip it, and move
any `gh_…` files in Downloads to the Trash.)

1. Go to **desktop.github.com** and download **GitHub Desktop**. Unzip it, drag
   **GitHub Desktop** into your **Applications** folder, and open it. This one is
   signed by GitHub, so macOS opens it normally.
2. Click **Sign in to GitHub.com**. Your browser opens: sign in as **krriiah** and
   approve. Back in the app, accept the name and email it suggests.
   (If it offers to hide your email, say yes.)
3. Choose **File → Add Local Repository…**, click **Choose…**, pick
   **Desktop → website**, and click **Add Repository**.
4. Click **Publish repository** (top right). Set:
   - **Name:** birding_website
   - **Keep this code private:** **untick** it (you chose public)
   then click **Publish Repository**. It uploads the site (about 45MB, so give it
   a minute).
   - Left it ticked by mistake? Nothing breaks. To make it public later, go to
     github.com/krriiah/birding_website → **Settings** → scroll to the bottom
     (**Danger Zone**) → **Change visibility** → **Change to public**, and confirm.
5. Tell Claude "it's published". Claude checks github.com/krriiah/birding_website.

## Part 2 — Link Cloudflare to the repository (about 5 minutes)

Do this once Claude says the repository is up.

1. Sign in at **dash.cloudflare.com**.
2. Go to **Workers & Pages** and click **autumn-block-9264** (the one that
   serves krishbirding.com).
3. Open **Settings**, find **Build** (it may say *Git repository*), and click
   **Connect**.
4. Choose **GitHub**. GitHub asks you to install the Cloudflare app: pick
   **Only select repositories**, choose **birding_website**, and approve.
5. Back in Cloudflare, set:
   - **Repository:** krriiah/birding_website
   - **Branch:** main
   - **Build command:** leave it **empty**
   - **Deploy command:** `npx wrangler deploy` (usually already filled in)
   - **Root directory:** leave as `/`
6. Click **Save** / **Connect**.

The labels on Cloudflare's pages may differ slightly from these; the settings
are what matter. If anything asks about a *new* Worker, stop: it must be the
existing **autumn-block-9264**, or krishbirding.com won't change.

## Part 3 — Claude checks it

Tell Claude "Cloudflare is linked". Claude saves a small test change; you press
**Push origin** in GitHub Desktop; Claude checks krishbirding.com shows it.

**From then on:** whenever Claude says a change is saved, open GitHub Desktop and
press **Push origin**. That's the whole deploy.

---

**What's public in the repository:** the site's code, the finished site, your
photos (already public on the site, location data removed), and these guides.
**Not** included: Claude's private notes about you and the project (they stay on
this Mac). Your Gmail is hidden; changes are signed with GitHub's private
address for krriiah.
