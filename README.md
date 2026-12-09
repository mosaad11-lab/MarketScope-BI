# MarketScope BI
### Marketing Campaign & Customer Insights Dashboard

MarketScope BI is an interactive Business Intelligence dashboard built with **Python, Pandas, Streamlit, and Plotly**. It explores customer profiles, historical campaign acceptance, product spending, and purchase-channel behavior using the supplied Marketing Campaign dataset.

> **Important scope note:** The dataset contains customer spending and campaign-response indicators, but does not provide advertising costs, impressions, clicks, or campaign-attributed revenue. This project therefore does **not** claim to calculate advertising ROI or causal campaign lift.

## Project objectives
- Compare acceptance rates across five previous campaigns and the last campaign.
- Identify customer segments with higher observed response rates.
- Compare recorded purchasing activity across website, store, catalog, and discount deals.
- Understand spending distribution across six product categories.
- Export the filtered customer records for further analysis.

## Dataset
The project uses the Marketing Campaign dataset supplied for this assignment, together with its data dictionary.

- Original supplied dataset copy: `data/marketing_data.csv`
- Working source file: `data/marketing_data_raw.csv`
- Data dictionary: `data/marketing_data_dictionary.csv`
- Cleaned app data: `data/marketing_data_clean.csv`
- Source grain: one row per customer
- Source size: 2,240 customer records and 28 original columns

### Data preparation
Run the preparation script to reproduce the cleaned file:

```bash
python scripts/prepare_data.py
```

The preparation workflow:
1. Trims whitespace from column names and selected text fields.
2. Parses customer enrollment dates and converts analysis fields to numeric types.
3. Removes duplicate rows (the supplied file currently contains none).
4. Treats the single implausible income value above 200,000 as missing.
5. Imputes missing income using the median for the customer's education group, with the overall median as a fallback.
6. Calculates age using **2014** as the reference year, aligned to the historical dataset period; ages outside 18–100 are marked unavailable for age segmentation rather than deleting the customer.
7. Creates total spending, total purchases, previous campaign acceptances, age group, income band, and household-children features.

See `data/data_quality_report.txt` for the preparation summary.

## Dashboard features
- **Four sidebar filters:** country, education, marital status, and age group.
- **Five KPI cards:** customers, last-campaign response rate, total recorded customer spending, average spending per customer, and previous campaign acceptances.
- **Interactive Plotly visuals:** campaign acceptance rate, campaign acceptance distribution, purchases by channel, product-category spending, response by age group, and income vs. spending relationship.
- **Automated insights:** dynamically highlights the strongest campaign, most-used channel, leading product category, and highest-response age segment for the selected audience.
- **Filtered CSV export:** downloads the currently filtered records.
- **Empty-state handling:** displays a clear message when filters return no customers.

## Repository structure
```text
MarketScope-BI/
├── app.py
├── data/
│   ├── marketing_data.csv
│   ├── marketing_data_raw.csv
│   ├── marketing_data_clean.csv
│   ├── marketing_data_dictionary.csv
│   └── data_quality_report.txt
├── scripts/
│   └── prepare_data.py
├── .streamlit/
│   └── config.toml
├── .gitignore
├── requirements.txt
└── README.md
```

## Run locally
Python 3.10 or newer is recommended.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Prepare the dataset
python scripts/prepare_data.py

# 4. Launch the dashboard
streamlit run app.py
```

## Deployment on Streamlit Community Cloud
1. Push this project folder to a GitHub repository.
2. Open Streamlit Community Cloud and connect the GitHub repository.
3. Select `app.py` as the application entry point.
4. Deploy and test the generated public URL.
5. Add the final live URL and screenshots to this README after deployment.

**Live dashboard:** https://marketscope-bi-rbqb5gve3tvvfrsh3nsq8v.streamlit.app/._

## Three actionable business recommendations
These are decision frameworks to validate against the dashboard's actual filtered results; they are not pre-claimed findings.

1. **Prioritize responsive audiences:** compare response rates across age, education, marital-status, and country segments. Test tailored messaging with the strongest observed segments, while checking sample sizes before reallocating budget.
2. **Match channel strategy to behavior:** use the purchase-channel chart to identify where customers currently transact most. Improve the customer journey on those channels and run controlled tests before shifting marketing investment.
3. **Align product messaging with spending patterns:** use category spending to tailor product bundles and campaign creative. Validate whether the segments with higher category spending also show stronger campaign response.

## Limitations
- This is historical customer-level data, not a live marketing platform feed.
- The campaign acceptance flags are observational; they do not establish that a campaign caused a purchase.
- The dataset does not include media spend, reach, impressions, clicks, or campaign-specific sales; advertising ROI cannot be calculated.
- Age is derived with 2014 as a reference year, not the current year.

## Tech stack
- Python
- Streamlit
- Pandas
- Plotly

## Windows quick start (automatic virtual environment)

1. Install Python 3.10 or newer. During installation, enable **Add Python to PATH**.
2. Extract the project ZIP file.
3. Double-click `setup.bat` once. It creates the local `.venv` folder and installs the packages from `requirements.txt`.
4. Double-click `run.bat` whenever you want to launch the dashboard. Streamlit will open it in your browser (usually at `http://localhost:8501`).

You do not need to create or activate the virtual environment manually. The `.venv` folder is generated on your own computer and is intentionally excluded from Git using `.gitignore`.
