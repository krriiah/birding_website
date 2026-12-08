# Connecting the site to GitHub — one-time setup

After this, publishing the site is just "Claude, publish it": Claude saves the
change and sends it to GitHub, and Cloudflare updates krishbirding.com by itself
within a minute or two. No more dragging the `upload` folder.

There are three parts. Parts 1 and 2 are yours because they're sign-ins; tell
Claude after each one.

---

## Part 1 — Install GitHub's sign-in tool on this Mac (about 3 minutes)

1. Go to **cli.github.com** and click **Download for Mac**. Open the file you
   get and click through the installer.
2. Open the **Terminal** app (press ⌘-Space, type *Terminal*, press Return) and
   paste this line, then press Return:

   ```bash
   gh auth login --web --git-protocol https
   ```

   - If it asks "Authenticate Git with your GitHub credentials?", answer **Y**.
   - It shows a short code like `ABCD-1234`. Press Return and a browser page
     opens: sign in as **krriiah** if asked, paste the code, and click
     **Authorize**.
   - The Terminal then says **Logged in as krriiah**. You can close it.

3. Tell Claude "GitHub is signed in". Claude then creates the public repository
   (it will be at github.com/krriiah/krishbirding) and uploads the site.

## Part 2 — Link Cloudflare to the repository (about 5 minutes)

Do this once Claude says the repository is up.

1. Sign in at **dash.cloudflare.com**.
2. Go to **Workers & Pages** and click **autumn-block-9264** (the one that
   serves krishbirding.com).
3. Open **Settings**, find **Build** (it may say *Git repository*), and click
   **Connect**.
4. Choose **GitHub**. GitHub asks you to install the Cloudflare app: pick
   **Only select repositories**, choose **krishbirding**, and approve.
5. Back in Cloudflare, set:
   - **Repository:** krriiah/krishbirding
   - **Branch:** main
   - **Build command:** leave it **empty**
   - **Deploy command:** `npx wrangler deploy` (usually already filled in)
   - **Root directory:** leave as `/`
6. Click **Save** / **Connect**.

The labels on Cloudflare's pages may differ slightly from these; the settings
are what matter. If anything asks about a *new* Worker, stop: it must be the
existing **autumn-block-9264**, or krishbirding.com won't change.

## Part 3 — Claude checks it

Tell Claude "Cloudflare is linked". Claude sends a test update and checks that
krishbirding.com shows it.

---

**What's public in the repository:** the site's code, the finished site, your
photos (already public on the site, location data removed), and these guides.
**Not** included: Claude's private notes about you and the project (they stay on
this Mac). Your Gmail is hidden; changes are signed with GitHub's private
address for krriiah.
