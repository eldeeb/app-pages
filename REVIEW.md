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

## New landing pages (Sanad, Nidaa, ByteDiet, Sirb, Qeyas)

Each app now has `index.html` (English) and `ar.html` (Arabic) next to its
privacy policy, built on the same layout as Wafi's page and sharing one
stylesheet, `landing.css`. Each app has its own color theme
(`theme-sanad`, `theme-nidaa`, `theme-bytediet`, `theme-sirb`, `theme-qeyas`), and every
color pair was checked against WCAG AA contrast. The footer links the apps
to each other, and the Sanad, Nidaa and ByteDiet privacy pages now link
back to their landing page.

The feature text comes from each app's screenshots, store listing, privacy
policy and code. Nidaa's privacy line now says prayer times are calculated
on the phone rather than that coordinates never leave it, because the
city-name lookup uses Android's Geocoder, which may contact Google.

**Screenshots.** Every gallery image is now a real screenshot taken from
the app's own repository, and each caption describes what its screenshot
shows. Sanad and ByteDiet's store images were cropped to the phone screen,
because their marketing frames already carry a headline and a phone
outline.

| App | Source in the app's repo | English | Arabic |
| --- | --- | --- | --- |
| Sanad | `fastlane/metadata/android/{en-US,ar}/images/phoneScreenshots` | 6, English | 6, Arabic |
| Nidaa | `docs/store/screenshots` | 6 | the same 6, starting with the Arabic one |
| ByteDiet | `docs/store/screenshots` | 6 | the English 6 (no Arabic set exists yet) |
| Sirb | `store/screenshots/{en,ar}` | 8, English | 8, Arabic |
| Qeyas | screenshot-test references in `app/src/screenshotTestDefaultDebug` | 3 | 3, starting with the Arabic home |

Features with no screenshot moved out of the gallery into the "Features"
cards or were dropped: Sanad's export formats and import, Nidaa's city and
calculation method (nearby mosques was dropped), ByteDiet's kept details and
replace-or-keep choice (folder picking and share were dropped), and Qeyas's
compass, sound meter, GPS and projects. Qeyas's screenshots are partial
screens from its screenshot tests, so its gallery uses wider frames; real
screenshots of the AR tape, level and other tools would make a fuller page.

The first two of each set also appear in the hero. The apps have no icons
on the site yet, so the header shows a letter in the app's color. To use a
real icon, swap `<span class="mark">…</span>` for an `<img>`, as Wafi does.

Still missing: a Google Play button for each app (add it once its listing
is public), a privacy policy and terms for Sirb before it ships, and Arabic
versions of the Sanad, Nidaa and ByteDiet privacy policies, which the
Arabic pages currently link to in English. Wafi keeps its own `site.css`
for now; moving it onto `landing.css` with a `theme-wafi` block would leave
one stylesheet for all five apps.
