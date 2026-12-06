# Sabha Materials

A single-page, slide-style website for Sabha. It has dhuns, prarthanas, ghoshna, pratigna, jaynad, stuti, arti (audio and video), kirtans, Satsang Diksha, a monthly schedule and daily Vicharan darshan. Dhuns and prarthanas can be read in English or Gujarati, verse by verse or as a full page.

Live site: https://sabhamaterials.web.app

## Use it offline

Download [sabhamaterials.html](https://raw.githubusercontent.com/parampateldev/sabhamaterials/main/sabhamaterials.html) (right click, Save Link As) and open it in any browser. No install and no internet needed for these parts:

- Dhuns, prarthanas, ghoshna, pratigna, jaynad, stuti and the fact sheet
- The photos used on those pages, which are built into the file

These parts need an internet connection, because they load from the website, baps.org or YouTube:

- Kirtans and Satsang Diksha
- Darshan photos
- Schedule images
- Arti audio and video

## Repository layout

```
sabhamaterials.html     the finished site, one file, ready to open
firebase.json           Firebase Hosting config
src/
  src.html              page template with placeholders
  new_css.css           styles for schedule, darshan, kirtan, diksha, arti
  new_js.js             code for those same sections
  songdata.py           Gujarati text and extra dhuns and prarthanas
  build.py              fills the template and writes sabhamaterials.html
  prep_data.py          builds kirtans.json, diksha.json and schedule.json
  fetch_kirtans2.py     downloads kirtans from Anirdesh
  fetch_anirdesh_all.py downloads every Anirdesh entry; all Dhoon and Prarthana ones become dhun and prarthana slides
  parse_diksha.py       parses Satsang Diksha pages
  baps/
    build_darshan.py    downloads Vicharan photos and writes darshan data
    vicharan_sel.txt    the chosen photos and captions per day
    cal_2026.txt        schedule entries for 2026
```

The book PDF, its extracted images and the downloaded source pages are not in this repository.

## Setup

You need Python 3.9 or newer and Pillow.

```
pip install pillow
```

### Just view or edit the page

Open `sabhamaterials.html` directly. To edit the interface, change `src/src.html`, `src/new_css.css` or `src/new_js.js`, then rebuild.

### Rebuild

`build.py` expects these folders next to it, which are not committed:

- `out/`  WebP images that get embedded into the page (hero, murti, guru photos and so on)
- `an/`  Anirdesh text (`dhoon.json`, `prarthana.json`, `kirtans_all.json`, diksha pages)
- `site/`  generated data and images (`schedule.json`, `data/`, `img/`)

Generate the data first, then build:

```
python3 fetch_kirtans2.py        # needs an/kirtan_index.json
python3 fetch_anirdesh_all.py    # all dhuns and prarthanas, writes an/kirtans_full.json
python3 parse_diksha.py          # needs an/diksha/*.html
python3 prep_data.py             # writes site/data and site/schedule.json
python3 baps/build_darshan.py site --keep 14   # Vicharan photos, newest 14 days only
python3 build.py                 # writes sabhamaterials.html
```

`build.py` stops with an error if an em dash or en dash ends up in the output.

### Run locally

The kirtan, diksha, darshan and schedule data are loaded with `fetch`, so serve the folder instead of opening the file:

```
cd site
python3 -m http.server 8765
```

Then open http://localhost:8765/sabhamaterials.html after copying the built page into `site/`.

### Deploy

```
npm install -g firebase-tools
firebase deploy --only hosting:sabhamaterials --project <your-project>
```

Set `public` in `firebase.json` to the folder that holds the built page, `data/` and `img/`.

## Updating Darshan and the Schedule

baps.org sits behind Cloudflare, so these pages cannot be fetched with plain scripts. Open the page in a normal browser, copy the photo names and captions into `src/baps/vicharan_sel.txt` (format is in the docstring of `build_darshan.py`), and run `build_darshan.py` again. Schedule entries live in `src/baps/cal_2026.txt`.

## Content and credits

- Dhuns, prarthanas and the program material follow the Sabha Materials book.
- Kirtans and Satsang Diksha text come from [Anirdesh](https://anirdesh.com).
- Darshan photos and the calendar come from [baps.org](https://www.baps.org).

All devotional content belongs to its original publishers. This repository only holds the code that presents it. Please check with BAPS before reusing the material in other places.
