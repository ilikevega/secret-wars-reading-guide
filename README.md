# Secret Wars Reading Guide

An interactive digital reading guide and progress tracker for Jonathan Hickman's complete Secret Wars saga — 258 issues across nine story arcs, from S.H.I.E.L.D. (2010) to Secret Wars (2015).

**Live site (this fork):** https://ilikevega.github.io/secret-wars-reading-guide/

**Original site:** https://walterdlee.github.io/secret-wars-reading-guide/

> **About this fork:** made for **macOS and iOS with the Marvel Comics app installed**. Marvel Unlimited was replaced by the Marvel Comics app in November 2026. In this fork, every cover link opens the issue straight in that app, on an iPhone or iPad and on an Apple-silicon Mac. On a Mac without the app, links do nothing. Android and Windows still work, as described under "Comic links", but they aren't the target. The fork also adds 10 tie-ins the original guide left out. Google sign-in needs the fork's own Supabase project (see "Setting up sign-in"). Until it's set up, sign-in is hidden and progress is saved in each browser.

---

## What is this?

This site lets you track your reading progress through Hickman's Marvel run issue by issue. Each issue includes cover art, a link to read it in the Marvel Comics app (formerly Marvel Unlimited), and release date metadata. Mark issues as you finish them, track your progress arc by arc, and work your way through all nine story arcs in the correct reading order.

On iOS and Android, comic links open the issue directly in the Marvel Comics app if it's installed, and fall back to the issue's page on marvelcomicsapp.com if not. On a Mac, they open the issue in the Mac version of the app.

Sign in with Google to sync your progress across devices — your reading state is saved to the cloud and merged automatically on any device you sign in to. Without an account, progress is stored locally in your browser as before.

---

## Using it

- **Up next** shows your next unread issue with one button to open it in the Marvel Comics app. On arc and search screens it stays docked at the bottom.
- **Arcs** each have their own screen. Tap the arc's name to switch arcs on a phone; on iPad and desktop they sit in a sidebar.
- **Issue cards** show the cover, series, issue number, release date and the issue's place in the arc. Tick the box, or swipe the card to the right, to mark it read. A tick remembers the date, which drives the "read this week" pace line. "Mark all read" (in the arc's ⋯ menu) records no dates.
- **Filters** show all or only unread issues, hide optional ones, and jump to the next unread issue.
- **Search** finds issues across all arcs by series name, issue number or both ("new avengers 12").
- **Light and dark** follow the device setting.
- **Add to Home Screen** (Safari: Share, then Add to Home Screen) installs it like an app. `sw.js` keeps the pages and the reading list available offline; covers are not stored, so offline you see only covers the browser already has.

App icons are drawn by `tools/make_icons.py`.

---

## Comic links

Marvel Unlimited was replaced on November 16, 2026 by the **Marvel Comics** app, built and run by WEBTOON (iOS App Store id `6818062526`, Android package `com.webtoon.marvelcomics`). The new app uses its own issue IDs, so each issue in `hickman-reading-list.json` now has two:

- `id` / `url`: the original marvel.com (Marvel Unlimited) ID, kept unchanged. Progress is still saved under this ID, so nobody loses their checkmarks.
- `mcId`: the issue's ID in the Marvel Comics app.

Each `mcId` was found by opening `https://www.marvelcomicsapp.com/mu/issues/<id>`, the new site's own redirect for old Marvel Unlimited IDs, and recording which `/issues/<mcId>` page it landed on. Every match was checked against the issue title. `tools/add_mc_ids.py` merges that mapping into the JSON.

What each link opens:

| Where | Link |
|---|---|
| Mac | `marvelcomicsapp://issueHome?issueId=<mcId>`: opens the Mac app only (the browser may ask once). Without the app installed, nothing happens |
| Windows, Linux | `https://www.marvelcomicsapp.com/issues/<mcId>` (the issue's web page; there is no app for these) |
| iPhone, iPad, Android | `https://goto.marvelcomicsapp.com/w9za?af_dp=marvelcomicsapp://issueHome?issueId=<mcId>&...`, with the same web page as the fallback |
| Issue with no `mcId` | `https://www.marvelcomicsapp.com/mu/issues/<id>`, which redirects to the right issue |

Where these formats come from. Marvel does not document them; they are read from the app's own public files:

- `goto.marvelcomicsapp.com` is the app's AppsFlyer OneLink domain. Its `/.well-known/apple-app-site-association` claims `/w9za/*` for the iOS app, so iOS opens it as a universal link. Google's Digital Asset Links API lists the same host as a verified App Link for `com.webtoon.marvelcomics`.
- `marvelcomicsapp://issueHome?issueId=<mcId>` is the in-app address that marvelcomicsapp.com itself puts in its "open in app" links (the `af_dp` / `deep_link_value` parameters in its web bundle). There is also `marvelcomicsapp://viewer?issueId=<mcId>`, which goes straight to the reader.
- The `af_web_dp`, `af_ios_url` and `af_android_url` parameters are AppsFlyer's standard OneLink parameters: if the app is not installed, the link goes to the web page.

If the app ever changes these formats, only `comicLink()` in `reading-list.html` needs editing.

## Setting up sign-in (progress sync)

Sign-in uses Supabase with Google accounts. Until it is set up, sign-in is hidden and progress stays in each browser. One-time setup, all free tier:

1. **Supabase project.** Create one at [supabase.com/dashboard](https://supabase.com/dashboard). In **SQL Editor**, run [`supabase/schema.sql`](supabase/schema.sql): it creates the `progress` table, which each user can only read and write for themselves.
2. **Google OAuth client.** In [Google Cloud](https://console.cloud.google.com/auth/clients/create), create an OAuth client of type **Web application**:
   - Authorized JavaScript origins: `https://ilikevega.github.io`
   - Authorized redirect URIs: the callback URL shown on Supabase's Google provider page (`https://<project-ref>.supabase.co/auth/v1/callback`)
   - Under **Audience**, add your own Google account as a test user, or publish the app.
3. **Connect them in Supabase.** In **Authentication > Sign In / Providers > Google**, paste the client ID and client secret and enable it. Then in **Authentication > URL Configuration**:
   - Site URL: `https://ilikevega.github.io/secret-wars-reading-guide/`
   - Redirect URLs: `https://ilikevega.github.io/secret-wars-reading-guide/**`
4. **Give the site its keys.** Add two repository secrets, from the dashboard's **Connect** dialog or **Settings > API Keys**:
   - `SUPABASE_URL`: `https://<project-ref>.supabase.co`
   - `SUPABASE_KEY`: the **publishable** key (`sb_publishable_...`), which is meant to be public in browser code. Never use the secret key here.

   Then redeploy (re-run the last "Deploy to GitHub Pages" run, or push to `main`). The deploy step writes both values into the pages.
5. **Google's own sign-in button.** [`google-signin.js`](google-signin.js) replaces the Sign In buttons with Google's button and signs in with `signInWithIdToken`. With Supabase's redirect flow, Google's page says "Sign in to `<project>.supabase.co`", which looks untrustworthy. With this button, Google hands the sign-in straight to the site. Put your Google **Web client ID** in `GOOGLE_CLIENT_ID` at the top of that file (client IDs are public). If Google's script can't load, the old button and redirect flow still work.

Sources: Supabase's [Sign in with Google](https://supabase.com/docs/guides/auth/social-login/auth-google), [API keys](https://supabase.com/docs/guides/api/api-keys) and [Redirect URLs](https://supabase.com/docs/guides/auth/redirect-urls) docs.

## Tie-ins added (December 2026)

The v3 guide image lists 248 issues, all of which were already here (plus Fantastic Four #605.1). The old "254" count on the site never matched the data. Ten issues were added, all from Marvel's own Hickman collections (Avengers by Jonathan Hickman Omnibus Vol. 1, Complete Collections Vols. 1-2, the Infinity trade paperback). Credits were checked on each issue's page in the Marvel Comics app (`tools/add_tie_ins.py`):

| Issue | Writer | Where it goes | Optional |
|---|---|---|---|
| Free Comic Book Day 2013 (Infinity) #1 | Hickman (art: Jim Cheung) | Start of Infinity: the event's prologue | No |
| Infinity: Against the Tide Infinite Comic #1-2 | Jason Latour | After Infinity #1 and #2, released the same days | Yes |
| Astonishing Tales: Mojoworld #1-6 (digital, 2008-09) | Hickman (art: Nick Pitarra) | Start of Avengers World: Cannonball and Sunspot before they join | Yes, Hickman bonus |
| Shang-Chi: Master of Kung Fu (2009) #1 | Anthology; Hickman wrote one of its four stories | Before Avengers (2012) #6 | Yes, Hickman story only |

Covers for added issues come from Marvel's own image server (`cdn.marvel.com`), like the rest of the list. The exception is FCBD 2013 (Infinity), which marvel.com does not list, so its cover comes from WEBTOON's image server (`pstatic.net`). Some ad blockers block that server: then that cover is blank, and in the same browser the Marvel Comics website shows no covers or comic pages either. Allowing `marvelcomicsapp.com` in the blocker fixes both.

Deliberately left out: the 31 non-Hickman Infinity tie-ins in Marvel's "Infinity: The Complete Event" guide (Captain Marvel, Thunderbolts, Infinity: The Hunt and more), the Secret Wars Battleworld tie-ins (Hickman wrote none of them), and background events (Original Sin, AXIS).

## Reading order: series by series or interwoven?

Read the arcs in order, one block at a time, and inside each block follow the list exactly. Several fan guides and Marvel's own guides agree on this:

- Where titles ran together and cross over, the list already weaves them issue by issue: Fantastic Four #600-611 with FF #12-23, Avengers with New Avengers, Infinity with both, and Time Runs Out. That matches Marvel's official "Infinity: The Complete Event" and "Avengers: Time Runs Out" guides in the app.
- S.H.I.E.L.D., Secret Warriors, Fantastic Four and the Ultimate books came out at overlapping times but tell separate stories. No guide interleaves them issue by issue. Marvel's "Reading Guide: Jonathan Hickman" lists them series by series, in launch order: Secret Warriors, Fantastic Four, S.H.I.E.L.D., FF, then Avengers. This list puts S.H.I.E.L.D. first, as the v3 guide does. Starting with Secret Warriors instead is equally valid.

---

## Built with

- Vanilla HTML, CSS, and JavaScript — no frameworks
- [Supabase](https://supabase.com) — Google OAuth and cloud progress sync
- [Emreparker's Marvel Comics Metadata API](https://marvel.emreparker.com/) — used to collect issue metadata (cover art, Marvel Unlimited links, release dates)

---

## Credits

### Reading List — @bfred & @Thorn

This site is solely a digital checklist version of the [reading guide](https://www.reddit.com/r/MarvelUnlimited/comments/1iyevvt/updated_secret_wars_reading_guide_hickmans_saga/) curated by @bfred and @Thorn on r/MarvelUnlimited. Additional credit to /u/mistaketheory, /u/canyonjump, /u/CorrupedEvil, /u/ShinCoal & /u/GamiSB for v2 (as noted on the guide).

### Marvel Comics Metadata API — /u/Foxklau

/u/Foxklau's [Marvel Comics Metadata API](https://marvel.emreparker.com/) was used to collect all the metadata needed to build the reading list (cover art, links to Marvel Unlimited, release dates).

Thanks to both for making it possible to create this digital reading guide!

---

## Disclaimer

This is an independent, non-commercial fan project. It is not affiliated with, endorsed by, or connected to Marvel Entertainment, LLC, Marvel Studios, or The Walt Disney Company. All comic titles, characters, and related indicia are trademarks and © Marvel Entertainment, LLC. No copyright infringement is intended.
