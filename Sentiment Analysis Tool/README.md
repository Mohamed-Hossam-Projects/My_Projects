# Sentiment Analysis Tool

A Tkinter desktop application for importing customer reviews and running text analytics, sentiment analysis, clustering, topic modeling, machine-learning classification, and reporting.

## Features

- Import CSV, Excel, JSON, or text files
- Detect and normalize review text columns
- Filter data by date and text criteria
- Analyze sentiment with VADER or TextBlob
- Export sentiment results to CSV and Excel
- Generate bar, pie, box, word-cloud, and topic charts
- Train a logistic-regression text classifier
- Group reviews with K-Means
- Extract topics with latent Dirichlet allocation
- Save, load, and export trained models

## Requirements

```powershell
python -m pip install pandas numpy matplotlib seaborn wordcloud textblob scikit-learn nltk joblib openpyxl tkinter
```

Optional packages:

- `langdetect` for language detection
- `tkcalendar` for date-picker controls
- `vaderSentiment` only if not using NLTK VADER resources

On first VADER use, the application attempts to download the NLTK lexicon.

## Run

```powershell
cd ".\Sentiment Analysis Tool"
python main.py
```

## Input Data

The application recognizes a text column containing names such as `review`, `text`, `comment`, `feedback`, or `message`. CSV, XLSX, JSON, and TXT files are supported.

## Output

Generated files are organized under `outputs/` next to `main.py`, regardless of the directory used to launch the app:

- `outputs/data/`: exported review data
- `outputs/charts/`: saved charts
- `outputs/reports/`: reports and PDF chart bundles
- `outputs/models/`: saved machine-learning models
- `outputs/database/`: analysis history database
- `outputs/logs/`: application log

Save dialogs open in the matching folder by default. You can still choose another location in a dialog.
