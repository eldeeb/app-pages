# Review: app-pages (December 2026)

A UI/UX review, then an architecture review, of this site: the Wafi landing
page, Wafi's privacy policy and terms, the privacy policies for Sanad, Nidaa
and ByteDiet, and `wafi/sources.json`, the source directory the Wafi app
downloads. The apps' own source code was not reachable from this review, so
it is not covered here. Sirb was left out on purpose.

## What was fixed on this branch

### UI and UX

- **Unreadable links in dark mode (Sanad, Nidaa, ByteDiet policies).** In dark
  mode these pages kept the browser's default link blue on `#121212`, a
  contrast of about 2:1 (WCAG asks for 4.5:1). Links are now `#8ab4f8`
  (8.9:1), and visited links `#c58af9` (7.5:1).
- **Policy pages ignored dark mode for built-in controls.** Added
  `color-scheme: light dark`, so scrollbars and form controls follow the theme.
- **No way back from Wafi's privacy policy and terms.** Each language section
  now starts with a link back to the matching landing page (English or
  Arabic). The Arabic section also gets a link back to English, so
  switching works both ways.
- **Language links read in the wrong voice.** The "العربية" and "English"
  links now carry `lang` and `hreflang`, so screen readers pronounce them
  correctly.
- **Contact was unreachable from the menu on phones.** Under 600px every
  menu link except the language switch was hidden. Contact now stays
  visible. Screenshots and Features are still hidden to save space.
- **Keyboard focus was hard to see on the dark header and the Pro band.**
  The focus ring there now uses the light green accent, not the dark green
  that sat at 3.1:1.
- **Screenshot links repeated the caption.** Each gallery image's alt text
  now says it opens the full-size screenshot (English and Arabic), so screen
  reader users know where the link goes.
- **Link previews.** Added Open Graph title, description and locale tags to
  both landing pages, so shared links show a proper title and summary.

### Architecture

- **One stylesheet for every policy page.** The same inline `<style>` block
  was copied into five pages and had already drifted apart: Wafi's pages had
  a dark-mode link color and the others did not. The styles now live in
  `policy.css`, and each page sets only its accent color (`--accent`,
  `--accent-dark` on `<body>`).
- **A check for the source directory.** Every Wafi install downloads
  `wafi/sources.json` about once a week, so one broken commit breaks the
  source directory for every user. `tools/validate_sources.py` checks the
  JSON parses, required fields and types, unique ids, known categories,
  `https` for every homepage, logo and feed, `#RRGGBB` colors, and no feed
  used twice. `.github/workflows/validate-sources.yml` runs it on every push
  or pull request that touches the file. The current file passes (3,421
  sources, 3,544 feeds, version 31).

## What was left, and why

- **Sanad, Nidaa and ByteDiet policies are English only.** Their audience is
  largely Arabic-speaking, and Wafi already has a full Arabic version.
  These are legal texts in your name, so the Arabic versions should be
  written or checked by you rather than added here.
- **"View on Google Play" sits next to "Public release pending".** If the
  Play listing isn't public yet, visitors land on a "not found" page. Worth
  hiding the button, or relabeling it, until the listing is live.
- **`hreflang` and preview images need full addresses.** Search engines
  ignore relative `hreflang` links, and `og:image` must be an absolute URL.
  Both can be added once the site's final address is settled.
- **Google Fonts on the landing pages.** Loading fonts from Google sends
  each visitor's IP address to Google. For a product whose pitch is "no
  trackers", self-hosting the three font families would remove that.
- **Size of `sources.json`.** It is 2.1 MB (about 317 KB compressed), fetched
  weekly. GitHub Pages sends an `ETag`; if the app sends `If-None-Match`,
  unchanged weeks cost almost nothing. This couldn't be checked without the
  app's code.
- **No page at the site root.** `/` returns 404. Whether to list all your
  apps publicly there is your call, so nothing was added.

## How to check

```
python3 tools/validate_sources.py
```

Then open `wafi/index.html`, `wafi/ar.html` and any policy page in a browser,
in both light and dark mode, and at phone width.

## New landing pages (Sanad, Nidaa, ByteDiet, Sirb)

Each app now has `index.html` (English) and `ar.html` (Arabic) next to its
privacy policy, built on the same layout as Wafi's page and sharing one
stylesheet, `landing.css`. Each app has its own color theme
(`theme-sanad`, `theme-nidaa`, `theme-bytediet`, `theme-sirb`), and every
color pair was checked against WCAG AA contrast. The footer links the apps
to each other, and the Sanad, Nidaa and ByteDiet privacy pages now link
back to their landing page.

The feature text comes only from what the privacy policies (and, for Sirb,
your own description) already say. Check it against the apps before
publishing, and add anything they leave out, such as what Pro includes.

**Screenshots to replace.** The images in each `assets/` folder are
placeholders that show the number, caption and file name they stand for.
Replace each with a real 648 × 1440 WebP screenshot under the same name
(Wafi's use the same size):

| App | English | Arabic | What each one shows |
| --- | --- | --- | --- |
| Sanad | `en-1` … `en-6` | `ar-1` … `ar-6` | scanning, text recognition, search, folders and tags, export, PDF password |
| Nidaa | `en-1` … `en-6` | `ar-1` … `ar-6` | today's times, Athan alert, Qibla compass, city and method, silent mode, nearby mosques |
| ByteDiet | `en-1` … `en-6` | `ar-1` … `ar-6` | folders, quality, kept details, charging, savings, compress and share |
| Sirb | `en-1` … `en-3` | `ar-1` … `ar-3` | photo ID, sound ID, offline |

The first two of each set also appear in the hero. The apps have no icons
on the site yet, so the header shows a letter in the app's color. To use a
real icon, swap `<span class="mark">…</span>` for an `<img>`, as Wafi does.

Still missing: a Google Play button for each app (add it once its listing
is public), a privacy policy and terms for Sirb before it ships, and Arabic
versions of the Sanad, Nidaa and ByteDiet privacy policies, which the
Arabic pages currently link to in English. Wafi keeps its own `site.css`
for now; moving it onto `landing.css` with a `theme-wafi` block would leave
one stylesheet for all five apps.
