# Israel García Domínguez — personal website

Published at **https://israelgad.github.io/** using GitHub Pages. The complete website is hosted here directly, with four pages, local fonts and images, and a downloadable CV. It has no iframe or dependency on Google Sites or ChatGPT Sites.

## Update content

The visual palette is inspired by the Universitat de València Faculty of Economics reference supplied by the owner: deep navy `#082b3e`, orange `#ff8a00`, and white. Orange buttons use dark navy text; small orange labels use the darker `#a14a00` for readable contrast. Warm cream section backgrounds, orange link details, dates, and short section rules carry the accent throughout the site. Colours are defined in `static/styles.css`; the browser theme colour and existing initials favicon match. No university logo or new affiliation has been added. Add an institutional logo only when the owner supplies it and requests placement. Keep page URLs, canonical tags, verification data and sitemap settings intact during visual updates. The stylesheet and favicon URLs include asset versions to refresh cached assets; update the relevant version when needed for subsequent theme changes.

Edit `site-data.json`. It contains the biography, research, projects, teaching, academic activities, and contact details. Keep the personal email `israelgarcia_dominguez@hotmail.com` and omit phone numbers. Preserve publication status and distinguish projects, working papers and publications.

Commit and push changes to `main`. The **Publish academic website** GitHub Actions workflow builds the pages and publishes `dist/` to GitHub Pages automatically. Only the generated site is deployed; scripts, source data, and this README remain in the public source repository.

`build.py` uses only Python's standard library. Styles, browser interactions and public assets are in `static/`. Do not edit the generated `dist/` files. Set `site_url` in `site-data.json` when changing the primary domain; it controls canonical tags, social metadata, structured data and the sitemap.

## CV

The downloadable CV is `static/assets/Israel-Garcia-Dominguez-CV.pdf`. Its website link points to the GitHub Pages address. It uses the owner's personal email and contains no phone number. `prepare-cv.py <original-pdf>` can prepare a new website copy from the original three-page CV layout; it requires PyMuPDF and preserves the original. The private original CV is not stored here.

## Local preview and verification

Run `python build.py`, then `python -m http.server 8765 --bind 127.0.0.1 --directory dist`. Open `http://127.0.0.1:8765/`.

`python verify.py` checks content, navigation, responsive layouts, assets, metadata and downloadable CV access using the separately installed Python Playwright package and Chromium. Install these only if browser checks are needed. Screenshots and results go to ignored `output/playwright/`. `WEBSITE_TEST_URL` can point those checks at the published website.

## Search discovery

The build produces `robots.txt` and `sitemap.xml` with the GitHub Pages URLs. The GitHub address is a separate Google Search Console property from the former websites. The owner's supplied HTML verification value is configured as `google_site_verification` in `site-data.json` and rendered into every page's head. Keep this value on subsequent updates. Once it is published, the owner must complete verification in Google Search Console, submit `sitemap.xml`, and request indexing. Installing the tag does not itself confirm verification or indexing.

## Attribution

The portrait is the owner's photo from the original Google Site. `static/assets/fiscal-reform-figure1.png` is the unmodified Figure 1 from García & Hayo (2026), used with the article's CC BY 4.0 attribution and license link on the homepage. DM Sans and Source Serif font license files accompany their locally hosted font files. This repository does not grant a blanket license over personal text, the CV, portrait or academic publications.
