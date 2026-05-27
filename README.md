# AI Sales Prediction System for Retail Growth

An end-to-end Business Intelligence and predictive analytics solution using the **Superstore Sales dataset** to forecast monthly and yearly retail sales, identify revenue risks, analyze seasonal buying trends, and pinpoint margin leakages.

This system combines a Python-based modeling pipeline with a modern, interactive web-based dashboard featuring dark mode and glassmorphism styling.

---

## 🌟 Unique Features

1. **AI-Driven Forecasting**: Comparison of **Linear Regression** (for long-term trends) and **Seasonal ARIMA** (SARIMAX) models.
2. **Revenue Risk Analysis**: Scenario modeling (Optimistic, Baseline, Downside) using 95% confidence intervals to identify and size Revenue at Risk.
3. **Retail Seasonality & Festival Trends**: Automated classification of monthly retail cycles (Holiday Rush, Back-to-School, Winter Lull).
4. **Portfolio Analysis**: Performance matrices mapping sales shares and net profit margins by category and sub-category.
5. **Margin Leakage Audit**: Identification of unprofitable transactions and high-risk segments (e.g., Tables sub-category).
6. **Interactive Risk Simulator**: A slider-driven frontend simulator letting managers stress-test sales declines and calculate working capital impact.

---

## 🛠️ Tech Stack

* **Modeling & Data Pipeline**: Python 3.12, Pandas, NumPy, Scikit-learn, Statsmodels.
* **Static Visualizations**: Matplotlib, Seaborn.
* **Interactive Frontend**: HTML5, Vanilla CSS3 (Custom Glassmorphism), JavaScript (ES6+), [Chart.js](https://www.chartjs.org/) (via CDN).

---

## 📁 Project Structure

```text
├── data/
│   ├── raw/                 # Downloaded raw superstore.csv
│   └── processed/           # Cleaned and resampled CSV datasets
├── src/
│   ├── data_pipeline.py     # Data cleaning, feature engineering, and aggregations
│   ├── forecasting_engine.py# SARIMAX & Linear Regression models and risk scenario splits
│   ├── generate_visualizations.py # Code to generate high-quality report images
│   └── export_dashboard_data.py   # Aggregates results into JSON for the frontend
├── dashboard/
│   ├── index.html           # Glassmorphism HTML layout
│   ├── style.css            # Custom responsive styles and design tokens
│   ├── app.js               # Dynamic Chart.js and Simulator logic
│   └── data.json            # Processed analytics exported by Python
├── reports/
│   ├── images/              # Output charts (sales_forecast.png, etc.)
│   ├── executive_report.md  # Detailed BI report for C-level leadership
│   ├── presentation_insights.md # Slide outline for executive presentation
│   └── interview_qa.md      # BI Analyst Interview Questions & Answers
├── requirements.txt         # Python package dependencies
├── download_data.py         # Programmatic data downloader
└── README.md                # Project documentation (this file)
```

---

## ⚙️ Installation & Running

### 1. Set Up Environment
Clone the repository, open a terminal in the root folder, and install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Download Dataset
Download the standard Superstore Sales dataset from the verified mirror:
```bash
python download_data.py
```

### 3. Run Preprocessing Pipeline
Clean and structure the data:
```bash
python src/data_pipeline.py
```

### 4. Train Models & Generate Forecasts
Fit Linear Regression and Seasonal ARIMA, and calculate risk bands:
```bash
python src/forecasting_engine.py
```

### 5. Generate Report Charts
Generate static visualization plots for reports:
```bash
python src/generate_visualizations.py
```

### 6. Export Dashboard Data
Convert processed results into dashboard JSON format:
```bash
python src/export_dashboard_data.py
```

### 7. Run the Interactive Dashboard
Start a local web server to run the HTML/JS dashboard:
```bash
python -m http.server 8000 --directory dashboard
```
Open your browser and navigate to **[http://localhost:8000](http://localhost:8000)**.

---

## 📈 Model Performance & Accuracy Metrics

| Model | MAE | RMSE | MAPE (%) |
|---|---|---|---|
| **Linear Regression** (Trend Line) | $17,457.73 | $21,574.53 | 54.64% |
| **Seasonal ARIMA (SARIMAX)** | **$9,106.48** | **$12,191.05** | **25.79%** |

*Note: Seasonal ARIMA cut the forecasting error in half compared to Linear Regression by capturing the strong annual retail seasonal cycles.*

---

## 📋 Documentation & Analytical Reports

Explore our comprehensive BI analyst documents:
* 📄 **[Executive BI Report](file:///d:/internship/Task%202/reports/executive_report.md)**: Deep-dive business context, technical model explanations, risk evaluations, and strategic recommendations.
* 📊 **[Executive Presentation Outline](file:///d:/internship/Task%202/reports/presentation_insights.md)**: Slide deck script and speaking notes for a C-suite presentation.
* ❓ **[BI Analyst Interview Q&A](file:///d:/internship/Task%202/reports/interview_qa.md)**: Frequently asked interview questions covering timeseries math, revenue risk, and business cases.
