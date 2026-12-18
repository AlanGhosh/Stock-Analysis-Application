# Stock Analysis Dashboard

A local, interactive **Streamlit** application for screening, rating, annotating, and reviewing historical stock data. It combines multiple CSV datasets (`Info`, `DailyReport`, `Ratings`, `Alerts`, and `DataDump`), provides dynamic filtering and column visibility controls, persists inline edits directly to disk, and automates two-way file synchronization with **OneDrive**.

> **Data Source & Repository Sample Notice:** Upstream market and alert datasets are generated and populated by a companion pipeline in my [`Automated-Stock-Scraper`](https://github.com/AlanGhosh/Automated-Stock-Scraper) GitHub repository. The CSV files included in this repository are intentionally limited/trimmed for publishing purposes rather than representing a full production dataset.

## Features

* **Unified Market Summary Table:** Merges company metadata, daily market/analyst metrics, custom ratings, comments, and price alerts into a single editable `st.data_editor` view.
* **Dynamic Filtering & Sorting:**
  * Instant ticker search (`Search Ticker`) that bypasses range filters to locate any security quickly.
  * Quick toggles: **Show Only No Non-Buys** (`Hold` + `Underperform` + `Sell` = 0) and **Exclude Healthcare Stocks**.
  * Range filters (`Min`/`Max`) grouped into expandable sections:
    * **General Filters:** Rating, Analyst Count, Company Age
    * **Target Filters:** `Low/Curr`, `Average/Curr`, `High/Curr`
    * **Dynamic Metric Filters:** Automatically detected `Gain%`, `R2`, and `PosWeekRatio` columns
  * Configurable multi-column sorting (`Ascending` / `Descending`) and a one-click **Clear All Filters** button.
* **Customizable Column Visibility:** Sidebar checkboxes to hide or show entire column categories (`Info`, `General`, `Target`, `Analyst Recommendation`, `Analyst Targets`, `Gain%`, `R2`, `PosWeekRatio`, and `Alerts`).
* **Inline & Quick Editing with Persistence:**
  * Edit `Rating` and `Comment` directly inside the main table and commit changes using **Save All Edits**.
  * Check a row's **Select** box to open the **Quick Edit** panel for updating a single ticker's rating and comment with automatic timestamping (`MM/DD/YYYY HH:MM`).
* **Historical Data View:** Selecting a ticker displays its matching historical entries from `DataDump.csv` formatted with `YY/MM/DD` entry dates.
* **Automated OneDrive Sync Workflow:** Includes `Download.py`, `Upload.py`, and a PowerShell launcher that pulls the latest CSVs from OneDrive, launches the dashboard, and automatically uploads updated CSVs once the dashboard window is closed.

## Project Structure

```text
Stocks Program/
├── CSV/
│   ├── Alerts.csv          # Ticker notes, target flags, and target prices (limited sample for publishing)
│   ├── DailyReport.csv     # Daily metrics, analyst recommendations, targets, Gain%, R2, PosWeekRatio (limited sample)
│   ├── DataDump.csv        # Historical records keyed by Ticker and Entry_Date (limited sample)
│   ├── Info.csv            # Company metadata: Ticker, Name, Sector, Industry, Birth (limited sample)
│   └── Ratings.csv         # User-managed Ratings, Comments, and Last Updated Date
├── Program/
│   ├── Main_Dashboard.py   # Main Streamlit UI, filtering, sorting, and editing interface
│   ├── DataLoader.py       # Cached CSV loading, outer-merging, derived metrics, and cleaning
│   ├── Actions.py          # Session filter reset and CSV write/persistence handlers
│   └── Components.py       # Reusable numeric Min/Max range input UI component
└── Run Program/
    ├── Download.py         # Copies CSVs from OneDrive -> Local working folder
    └── Upload.py           # Copies CSVs from Local working folder -> OneDrive
```

> **Note:** In `Download.py`, the PowerShell launch script is currently appended at the bottom of the file. Before running `Download.py` directly with Python, separate those PowerShell lines into their own `.ps1` script (e.g., `Run_Dashboard.ps1`).

## Requirements & Installation

1. **Python 3.11+** (or compatible Python 3 environment)
2. **Install dependencies:**

   ```bash
   pip install streamlit pandas numpy
   ```

## Configuration

File paths are currently configured inside the scripts for Windows:

* **Working CSV directory (`DataLoader.py`):**

  ```python
  CSV_DIR = r"C:\Users\ajgho\Stocks Program\CSV"
  ```

* **OneDrive sync paths (`Download.py` & `Upload.py`):**
  Update `SOURCES` and `TARGETS` if your local or OneDrive directories differ.
* **Company Age Baseline (`DataLoader.py`):**
  `current_year = 2026` is used to calculate company `Age` from the `Birth` date column. Update this value as needed.

## Usage

### Option 1: Run the Dashboard Directly

From the `Program/` directory:

```bash
streamlit run Main_Dashboard.py
```

### Option 2: Automated Sync + Launch (PowerShell)

Using the PowerShell workflow (`Run_Dashboard.ps1`):

1. Runs `Download.py` to pull the latest CSV files from OneDrive into the local `CSV/` folder.
2. Launches `Main_Dashboard.py` in a separate window and waits for it to close.
3. Runs `Upload.py` to sync your updated `Ratings.csv` and other CSV files back to OneDrive.

## Data Schema Notes

Data files are normally produced by [`Automated-Stock-Scraper`](https://github.com/AlanGhosh/Automated-Stock-Scraper) (with trimmed sample versions committed here for publishing):

| File | Key Columns Used |
| ----- | ----- |
| `Info.csv` | `Ticker`, `Name`, `Sector`, `Industry`, `Birth` |
| `DailyReport.csv` | `Ticker`, `Strong_Buy`, `Buy`, `Hold`, `Underperform`, `Sell`, `Target_Low`, `Target_Avg`, `Target_High`, `Low/Curr`, `Average/Curr`, `High/Curr`, plus any `Gain%`, `R2`, and `PosWeekRatio` columns |
| `Ratings.csv` | `Ticker`, `Rating`, `Comment`, `Date` |
| `Alerts.csv` | `Ticker`, `Notes`, `Target`, `Target Price` |
| `DataDump.csv` | `Ticker`, `Entry_Date`, plus historical numeric/text metrics |

**Derived Columns (computed in `DataLoader.py`):**

* `Total_Non_Buy`: Sum of `Hold`, `Underperform`, and `Sell`.
* `Analyst_Sum`: Sum of `Strong_Buy`, `Buy`, `Hold`, `Underperform`, and `Sell`.
* `Age`: `2026 - Birth.year` (defaults to `0` when missing).