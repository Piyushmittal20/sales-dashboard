# 📊 Sales Performance & Customer Sentiment Dashboard

An interactive dashboard built with **Streamlit**, **Plotly**, and **TextBlob**.
It analyzes sales transactions (revenue, region, product, channel trends) and
customer review sentiment (polarity/subjectivity via NLP) side by side.

---

## Project Structure

```
sales-dashboard/
├── app.py                  # Main Streamlit app (run this)
├── generate_data.py         # Creates sample CSV data (run once first)
├── requirements.txt         # Python dependencies
├── README.md                 # This file
└── data/
    ├── sales_data.csv        # Generated: transactional sales data
    └── customer_reviews.csv  # Generated: customer text reviews
```

---

## Step-by-Step: Run in VS Code

### 1. Unzip and open the folder
Unzip `sales-dashboard.zip`, then in VS Code:
`File → Open Folder... → select "sales-dashboard"`

### 2. Open a terminal in VS Code
`Terminal → New Terminal` (or `` Ctrl+` ``)

### 3. Create a virtual environment (recommended)
```bash
python -m venv venv
```
Activate it:
- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Download the TextBlob corpora (one-time, needed for sentiment analysis)
```bash
python -m textblob.download_corpora
```
> If this step is skipped, TextBlob still works for polarity/subjectivity scoring,
> but the corpora improve accuracy for spelling correction / POS tagging. If you
> hit an error, you can safely skip it — the dashboard's core sentiment scoring
> does not require it.

### 6. Generate the sample dataset
```bash
python generate_data.py
```
This creates `data/sales_data.csv` and `data/customer_reviews.csv`
(1500 sales rows + 600 reviews). You can replace these later with your own CSVs,
or upload your own files directly from the app sidebar.

### 7. Run the Streamlit app
```bash
streamlit run app.py
```

### 8. View it in your browser
VS Code / Streamlit will automatically open:
```
Local URL: http://localhost:8501
```
If it doesn't open automatically, click the link in the terminal or paste it
into your browser manually.

---

## Using Your Own Data

The sidebar has two file-uploader widgets. To use your own data instead of the
generated sample, upload CSVs with these columns:

**sales_data.csv**
```
order_id, date, product, category, region, sales_channel, quantity, unit_price, discount_pct, revenue
```

**customer_reviews.csv**
```
review_id, date, product, region, review_text, rating
```

---

## What's Inside the Dashboard

- **KPI row:** total revenue, orders, average order value, units sold, average sentiment
- **Sales Overview tab:** revenue trend, channel split, monthly revenue vs. units, discount impact
- **Product & Region tab:** top products, regional revenue treemap, category × region heatmap, filtered data table
- **Customer Sentiment tab:** sentiment distribution, sentiment trend over time, polarity by product,
  polarity vs. subjectivity scatter, a searchable review table, and a live "try your own text" sentiment box
- **Sidebar filters:** date range, region, category, product — all charts update live

---

## Troubleshooting

- **"streamlit: command not found"** → make sure your virtual environment is activated, then re-run `pip install -r requirements.txt`.
- **Port already in use** → run `streamlit run app.py --server.port 8502` and open `http://localhost:8502`.
- **TextBlob corpora download fails (no internet in restricted environments)** → skip step 5, the app still runs fine.
