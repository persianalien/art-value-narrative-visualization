# What Makes Art Valuable?

An interactive narrative visualization exploring a counterintuitive finding:
artwork age has almost no relationship with auction price.

The project presents the data as a dark, museum-style exhibition rather than a
traditional dashboard. Visitors move through framed artworks, visual evidence,
age-based galleries, an interactive curator's desk, and a final examination of
how attention concentrates market value.

> **Art does not age into value. It is narrated into value.**

## Key Findings

- The correlation between artwork age and auction price is approximately `0.0395`.
- The price distribution is highly skewed: typical prices are far below the mean.
- The top 20% of artworks hold approximately `80.7%` of total auction value.
- Post-War works are strongly overrepresented in the expensive tier.
- Expressionism appears disproportionately often among high-value artworks.
- Artist reputation and repeated market recognition matter more than age alone.
- Signed works have a higher median price, but signatures do not fully explain elite prices.

## Experience

The scrollytelling exhibition includes:

- A visual challenge to the intuition that older art should be worth more
- An age-versus-price scatterplot
- Five chronological artwork rooms
- **The Curator's Desk**, where visitors can investigate period, movement, age, and price patterns
- An auction archive with search, filters, sorting, and local artwork matching
- A concentration-of-value comparison showing how a small group dominates the market

## Built With

- HTML
- CSS
- JavaScript
- D3.js
- Python
- pandas

No application backend or build system is required.

## Run Locally

### 1. Clone and enter the repository

```bash
git clone https://github.com/persianalien/art-value-narrative-visualization.git
cd art-value-narrative-visualization
```

### 2. Create or activate a Python environment

To create a new environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

If the local `venv` already exists:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

### 3. Install the dependency

```bash
python -m pip install pandas
```

### 4. Generate the website data

```bash
python data_processing.py
```

This creates:

- `data/art_clean.json`
- `data/summary.json`
- `data/art_story_data.js`

### 5. Start the local server

```bash
python -m http.server 8000
```

Open:

```text
http://localhost:8000
```

If your system does not provide the `python` command, use `python3` in the
commands above.

## Project Structure

```text
.
├── index.html              # Exhibition structure and narrative
├── style.css               # Dark museum visual system and responsive layout
├── script.js               # Interactions, charts, filtering, and image matching
├── data_processing.py      # Cleans the CSV and produces browser-ready data
├── assets/                 # Artwork images used by the exhibition
├── analysis/               # Exploratory scripts and saved analysis output
├── dataset/
│   ├── artDataset.csv      # Source dataset
│   └── README.txt          # Dataset notes
└── data/
    ├── art_clean.json
    ├── summary.json
    └── art_story_data.js
```

## Dataset

The source dataset contains 754 auction records with these fields:

- `price`
- `artist`
- `title`
- `yearCreation`
- `signed`
- `condition`
- `period`
- `movement`

`data_processing.py` converts prices and years into numeric values, calculates
artwork age, creates a clean signature flag, and produces the summaries used by
the website.

## Analysis Files

The `analysis/` directory preserves the exploratory work behind the narrative:

- `story_discovery_01.py` - distribution, outliers, concentration, and artist analysis
- `story_discovery_02.py` - inequality, fame, movement, age buckets, and price tiers
- `story_discovery_03.py` - signatures, condition, repeatability, interactions, and factor ranking
- `age_bucket_artworks.py` - representative works by age bucket
- `story_hunt.py` - early story exploration

## Notes

- Run commands from the repository root.
- The generated files in `data/` are included so the exhibition can also be opened directly.
- `0613AIGC_Ali/`, the local virtual environment, caches, and recordings are excluded from Git.
- The experience works best in a current version of Chrome, Safari, Firefox, or Edge.
