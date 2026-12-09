# RUKUS website

The official website for **RUKUS**, a multiplayer VR survival-horror game in development for Meta Quest,
made by RUKUS CORP.

It's a plain static site: HTML, CSS and a little JavaScript, with no framework, no build step before
deploying, no npm packages, no trackers and no requests to other sites (the font is self-hosted). Every
page in this repository is served exactly as committed. A small Python script keeps the shared parts of
the pages (header, footer, image markup) in sync.

## Pages

| URL | File | Notes |
|---|---|---|
| `/` | `index.html` | Home |
| `/game/` | `game/index.html` | How RUKUS plays |
| `/media/` | `media/index.html` | Key art and development captures, with a full-size viewer |
| `/support/` | `support/index.html` | Help, bug reports, community, safety, policies |
| `/privacy/` | `privacy/index.html` | Privacy Policy, version 1.1 (wording unchanged from the original page) |
| `/terms/` | `terms/index.html` | Terms of Service: **draft, not in effect**, hidden from search engines |
| `/updates/` | generated | Only exists once there is a real post (see below) |
| any missing URL | `404.html` | |

## Run it locally

Needs Python 3.9 or later (already on macOS).

```bash
python3 tools/serve.py
```

Then open <http://localhost:8000/rukus-website/>. The preview mirrors GitHub Pages: pages live under
`/rukus-website/`, missing pages get `404.html`, and nothing is cached, so a reload shows your latest edit.

## Edit pages

Edit the HTML files directly. Some regions are managed by `tools/site.py` and marked with comments:

| Region | Comes from |
|---|---|
| `<!-- site:head -->` | `partials/head.html`: icons, font, shared CSS and JS, Open Graph tags, canonical URL |
| `<!-- site:header -->` | `partials/header.html` and the `nav` list in `site.json` |
| `<!-- site:footer -->` | `partials/footer.html` |
| `<!-- site:figure id="…" -->` | an image from `content/media.json` |
| `<!-- site:gallery -->`, `<!-- site:gallery-index -->` | every group in `content/media.json` (Media page) |
| `<!-- site:link href="…" label="…" -->` | a link that works from any page (used by `404.html`) |

Don't edit inside those regions; change the source instead. After any change, run:

```bash
python3 tools/site.py build
```

It rewrites the regions, the updates pages, `sitemap.xml` and `robots.txt`, then checks the whole site:
internal links and anchors, images and their sizes and alt text, one `<h1>` per page, titles and
descriptions. `python3 tools/site.py check` runs only the checks. Commit the result; the hosting
platform runs nothing.

Styles are in `assets/css/`: `base.css` (colours, type, layout, header, footer, figures, the image
viewer), plus one file per kind of page (`home.css`, `game.css`, `media.css`, `doc.css`). Scripts are
in `assets/js/`: `site.js` (mobile menu, image fade-in) and `viewer.js` (full-size image viewer).
Everything works without JavaScript.

## Add screenshots

Screenshots must be real captures of RUKUS. Images are served as AVIF with a JPEG fallback, at two or
three widths each, from `assets/img/<group>/`.

1. Convert the source image (a PNG or JPEG at full resolution; it's never enlarged):

   ```bash
   python3 tools/images.py photo path/to/capture.png assets/img/underpark/new-name --widths 640,1280
   ```

   This needs macOS `sips`, `ffmpeg` and `cjpeg` (`brew install ffmpeg jpeg-turbo`).
2. Add an entry to the right group in `content/media.json`: `id` (`underpark/new-name`), `place`,
   `caption` and `alt` (describe what's in the picture for someone who can't see it). Groups can be
   added too; `layout` is `grid`, `single` or `row`.
3. Run `python3 tools/site.py build`. The Media page picks it up. To show it on another page, add
   `<!-- site:figure id="underpark/new-name" --><!-- /site:figure -->` there and build again.

The other image commands rebuild the logo (`logo`), the favicons (`icons`) and the link-preview image
(`og`); see the top of `tools/images.py`.

## Post a development update

Add one HTML file per post to `content/updates/`, then build. The format is in
[`content/updates/README.md`](content/updates/README.md). The first post creates `/updates/`, adds
**Updates** to the navigation and adds the posts to the sitemap. With no posts, none of it is published.

## Deploy

### GitHub Pages (the address in `site.json`)

1. On GitHub, open the repository's **Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**, then branch `main` and folder
   `/ (root)`, and save.
3. After a minute or two, the site is at <https://fademaybe.github.io/rukus-website/>.

`.nojekyll` tells GitHub Pages to serve the files as they are.

### Cloudflare Pages

Create a Pages project connected to this repository. Choose no framework preset, leave the build
command blank (there is no build step) and point the build output directory at the repository root,
where `index.html` is. Then set `url` in `site.json` to the Cloudflare address (or your custom domain),
run `python3 tools/site.py build` and push.

Keep `404.html` at the root: besides showing the not-found page, it stops Cloudflare Pages from
answering every missing address with the home page.

### Changing the address

Page links are relative, so the site works at any address. Only the canonical and Open Graph URLs,
`sitemap.xml`, `robots.txt` and the links on `404.html` use the address in `site.json` (`url`, which must
end with `/`). After changing it, run the build and commit.

Search engines only read `robots.txt` at the root of a domain, so on `fademaybe.github.io/rukus-website/`
it has no effect; it starts working with a custom domain or on Cloudflare. The Terms page carries its
own `noindex` tag while it's a draft.

## Assets

| What | Where | Source |
|---|---|---|
| Logo | `assets/brand/` | The official RUKUS logo, with the dark letters recoloured light for the dark site |
| Favicons | `favicon.ico`, `apple-touch-icon.png`, `assets/icons/` | The RUKUS app icon |
| Link preview | `assets/og/rukus-og.jpg` | Logo and key art |
| Key art and screenshots | `assets/img/` | In-engine captures from RUKUS development builds |
| Font | `assets/fonts/` | [Archivo](https://github.com/Omnibus-Type/Archivo) by Omnibus-Type, SIL Open Font License 1.1 (`OFL.txt`) |

## Repository layout

```text
index.html, 404.html          home page and not-found page
game/ media/ support/         site pages
privacy/ terms/               legal pages
assets/                       css, js, fonts, brand, icons, og, img
content/media.json            captions and alt text for every image
content/updates/              development update posts
partials/                     shared header, footer, head tags, update page templates
tools/site.py                 build and check (Python standard library only)
tools/serve.py                local preview server
tools/images.py               image conversion
site.json                     site address and navigation
```
