# Executive Presentation: AI Sales Prediction & Risk Management

**Title**: AI Sales Prediction System for Retail Growth  
**Presenter**: Lead Business Intelligence Analyst  
**Date**: May 2026

---

### Slide 1: Title Slide
* **Slide Title**: Driving Retail Growth through AI-Driven Forecasting
* **Subtitle**: Sales Predictions, Risk Mitigation, and Seasonal Inventory Optimization
* **Visual**: AI Sales Prediction System Logo, Dashboard URL (`http://localhost:8000`)
* **Key Message**: Transforming historical transactional data into predictive business intelligence to protect margins and drive revenue.

---

### Slide 2: Executive Summary
* **Slide Title**: High-Level Performance Metrics (FY 2021)
* **Bullet Points**:
  * **Sales Projection**: $878,503 (ARIMA Baseline) — **+19.8% YoY growth**
  * **Expected Profit**: $119,003 with a **13.5% Net Margin**
  * **Accuracy Upgrade**: Selected SARIMAX model achieves **25.8% MAPE** (vs. 54.6% for Linear Regression)
  * **Loss Prevention**: Identified **$155,510** in cumulative historical losses from excessive discounting
* **Speaker Notes**: "We are predicting solid growth for the upcoming year, but more importantly, we have built a risk mitigation framework that protects our margins from seasonal volatility and margin leakage."

---

### Slide 3: Model Comparison & Validation
* **Slide Title**: Why We Selected Seasonal ARIMA Over Linear Regression
* **Bullet Points**:
  * Linear Regression models trend but misses seasonality completely (MAPE: **54.6%**)
  * Seasonal ARIMA captures monthly spikes and post-holiday dips (MAPE: **25.8%**)
  * SARIMAX residuals successfully passed Ljung-Box (independence) and Jarque-Bera (normality) tests
* **Visual**: `sales_forecast.png` showing historical monthly sales and the forecasted 12-month ARIMA curve with 95% confidence intervals.
* **Speaker Notes**: "Linear trendlines tell us we are growing, but they are useless for inventory planning. Our SARIMAX model maps the monthly swings, allowing us to align procurement with actual demand."

---

### Slide 4: Retail Seasonality & Buying Cycles
* **Slide Title**: Synchronizing Procurement with Seasonal Cycles
* **Bullet Points**:
  * **Holiday Rush (Nov-Dec)**: Peak season. Generates over 30% of annual sales.
  * **Back-to-School (Aug-Sep)**: Secondary peak. High volume in office supplies.
  * **Winter Lull (Jan-Feb)**: Severe post-holiday drop-off.
* **Visual**: `seasonal_festival.png` showing cumulative sales across retail seasons.
* **Speaker Notes**: "Procurement must implement a 'step-down' strategy. Build stock starting in September, but immediately stop orders in mid-December to prevent carrying excess, depreciating inventory into the January lull."

---

### Slide 5: Product Category & Margin Analysis
* **Slide Title**: Portfolio Optimization: Sales vs. Net Profit Margin
* **Bullet Points**:
  * **Technology**: Core growth driver (13.7% Margin, highest profit share).
  * **Office Supplies**: High-volume cash generator (consistent demand, high transaction count).
  * **Furniture**: Profit drainer (low net margin due to shipping and discounting).
* **Visual**: `category_performance.png` pie chart (sales share) and bar chart (profit margins).
* **Speaker Notes**: "Technology is our most lucrative category. Office Supplies provides consistent cash flow. Furniture, however, requires immediate structural changes to protect our bottom line."

---

### Slide 6: Revenue Leakage Deep-Dive
* **Slide Title**: Addressing Margin Erosion & Unprofitable Orders
* **Bullet Points**:
  * Historically, **18.7%** of transactions are unprofitable, leaking **$155,510** in profit.
  * **Tables Sub-Category**: Net loss of **-$17,725.48** (8.6% negative net margin).
  * **Bookcases Sub-Category**: Net loss of **-$3,472.55**.
  * Primary Cause: Discretionary discounts exceeding 20% on bulky furniture items.
* **Visual**: `profit_loss_analysis.png` sub-category profit bar chart.
* **Speaker Notes**: "We are leaking substantial profits in Furniture. Tables alone lost us over $17k. We must restrict discretionary discounting on these high-shipping-cost items."

---

### Slide 7: Revenue Risk & Scenario Planning
* **Slide Title**: FY 2021 Financial Risk Scenarios
* **Bullet Points**:
  * **Upside Opportunity (Best Case)**: $1,251,028 (guides maximum inventory capacity)
  * **ARIMA Baseline (Expected Case)**: $878,503 (guides procurement & budgeting)
  * **Downside Risk (Worst Case)**: $505,978 (represents a **$372,525** downside variance)
* **Visual**: `yearly_trend.png` bar chart showing yearly comparison and 2021 risk bounds.
* **Speaker Notes**: "Our downside risk bound shows us what happens in a worst-case scenario. We recommend maintaining a $50,000 cash reserve to absorb this potential decline without impacting operational stability."

---

### Slide 8: Strategic Recommendations
* **Slide Title**: Actionable Recommendations for Executive Leadership
* **Bullet Points**:
  * **1. Restructure Discounts**: Cap table and bookcase discounts at 10% maximum.
  * **2. Seasonal Logistics**: Align supplier order calendar to increase stock in Q3 and slash orders in Q4.
  * **3. Budget Reallocation**: Shift 30% of marketing budget into Q3/Q4 to capture seasonal demand spikes.
  * **4. Alert System**: Monitor actual sales monthly against the ARIMA 95% lower bound to trigger cost-saving protocols.
* **Speaker Notes**: "By implementing these four structural recommendations, we can improve our net margin by an estimated 2.5% and prevent stockouts during peak seasons."
