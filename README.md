# Old Art Is Not Valuable. Attention Is.

This is a local scrollytelling web presentation for a narrative visualization competition.
It is styled as an interactive museum exhibition rather than a dashboard: framed
artwork panels, exhibition labels, spotlight lighting, parallax movement, and a
small number of story-critical visuals.

## Run

Generate the cleaned data files:

```bash
python data_processing.py
```

If your system uses `python3`, run:

```bash
python3 data_processing.py
```

If pandas is missing, install it first:

```bash
python -m pip install pandas
```

Start a local server:

```bash
python -m http.server 8000
```

Or:

```bash
python3 -m http.server 8000
```

Then open:

```text
http://localhost:8000
```

You can also open `index.html` directly after running `data_processing.py`.

## Files

- `index.html` - narrative page structure
- `style.css` - gallery-style editorial design
- `script.js` - scroll reveals and visualizations
- `data_processing.py` - cleans the CSV and writes local data files
- `data/art_clean.json` - cleaned artwork records
- `data/summary.json` - story summaries for the presentation
- `data/art_story_data.js` - local data payload for direct file opening

## Story

The presentation tests a simple intuition: old art should be more valuable.

The dataset suggests a different story:

- age-price correlation is very weak
- median price is far below mean price
- the top 20% of artworks hold most of the total value
- top-priced works cluster around Post-War and Contemporary periods
- signature helps typical prices, but does not explain elite prices by itself

The final claim:

> Art does not age into value. It is narrated into value.
