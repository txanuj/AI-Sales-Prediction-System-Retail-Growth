# Business Intelligence Analyst: Interview Q&A

This document compiles key technical and business questions that may arise during interviews or reviews regarding the **AI Sales Prediction System for Retail Growth** project.

---

### 1. Technical & Modeling Questions

#### Q1: Why did you choose Seasonal ARIMA (SARIMAX) over standard Linear Regression for this forecasting project?
**Answer**:  
Linear Regression assumes that observations are independent and models only a linear trend over time ($Sales = \beta_0 + \beta_1 \cdot t$). However, retail sales data is highly autocorrelated and seasonal. 
Linear Regression fails to capture the annual peaks (Q4 Holiday Rush) and troughs (Q1 Winter Lull), resulting in a high historical error rate (**MAPE of 54.64%**). 
Seasonal ARIMA (SARIMAX) models the correlation between consecutive months ($p$) and seasonal lags ($P$), differencing the series ($d, D$) to achieve stationarity, and smoothing random shocks ($q, Q$). By capturing the 12-month cyclical patterns, SARIMAX cut our forecasting error in half, achieving a **MAPE of 25.79%**.

#### Q2: What parameters did you use for the Seasonal ARIMA model, and how did you validate them?
**Answer**:  
We implemented a $SARIMAX(1, 1, 1) \times (1, 1, 1)_{12}$ model.
We validated the model using residual diagnostics from `statsmodels`:
1. **Ljung-Box Test**: The $p$-value was **0.18**, which is greater than 0.05. This confirms that the residuals are independent and resemble white noise, meaning the model captured all systematic information.
2. **Jarque-Bera Test**: The $p$-value was **0.81**, which is greater than 0.05. This indicates that the residuals are normally distributed, validating our confidence intervals.
3. **Heteroskedasticity Test**: The $p$-value was **0.50**, confirming that the variance of the residuals is constant over time.

#### Q3: What is stationarity, and why is it important for ARIMA forecasting? How did your pipeline handle it?
**Answer**:  
Stationarity means that a time series has constant mean, variance, and autocorrelation structure over time. Most time series models require stationarity to perform stable predictions. 
Since our monthly sales data contains both a positive growth trend and annual seasonality, it is non-stationary. Our SARIMAX model handled this by using **first-order differencing ($d=1$)** to remove the trend, and **seasonal differencing ($D=1$, lag=12)** to remove the yearly seasonal cycle.

---

### 2. Business & BI Analyst Questions

#### Q4: How can a company use the "Downside Risk Bound" (worst-case scenario) to improve revenue and operational stability?
**Answer**:  
The downside bound (the lower 95% confidence interval limit) provides a statistical worst-case scenario. Companies can leverage it in three ways:
1. **Working Capital Management**: The CFO can size the cash reserve required to survive a downturn. For example, if the baseline forecast is $878k and the downside bound is $506k, the company knows it faces a potential $372k sales deficit. Sizing capital reserves against this bound prevents cash flow insolvency.
2. **Inventory Cost Optimization**: Rather than stocking inventory to match the baseline or upside forecast, the company can maintain a "safety stock" representing the downside demand and use flexible supply contracts to scale up production if demand tracks toward the baseline.
3. **Dynamic Discount Control**: If actual sales performance tracks closely to the downside bound, the company can dynamically throttle promotional discount rates on low-margin products to preserve profitability.

#### Q5: Your analysis shows that 18.7% of all transactions were unprofitable. What recommendations would you make to the business based on this?
**Answer**:  
This is a critical case of **revenue leakage**. Our analysis identified that the losses are heavily concentrated in the *Tables* and *Bookcases* sub-categories under *Furniture*.
Recommendations:
1. **Implement Discount Caps**: Cap discretionary discounts on tables and bookcases to a maximum of 10%. Currently, average discounts exceeding 20% erode all profit margins.
2. **Bundle Pricing**: Bundle low-margin Furniture items with high-margin Accessories (from the Office Supplies category) to ensure a profitable cart size.
3. **Adjust Shipping Fees**: Since bulky furniture carries high logistics costs, restructure shipping fees so that the customer subsidizes freight costs for items discounted over 10%.

#### Q6: Explain how you classified and used "Retail Seasons" in your analytics.
**Answer**:  
Rather than using standard calendar quarters, we classified sales into retail-specific cycles:
* **Holiday Rush (Nov-Dec)**: High volume, promotional period.
* **Back-to-School (Aug-Sep)**: Office supplies and electronics volume surge.
* **Winter Lull (Jan-Feb)**: Post-holiday clearance, low demand.
* **Spring Reset (Mar-May)** & **Summer Peak (Jun-Jul)** & **Autumn Transition (Oct)**.

By aggregating sales and ticket sizes across these seasons, we identified that marketing budgets are currently misallocated. We recommend shifting 30% of the marketing spend from low-volume months (January/February) directly into pre-seasonal campaigns in July and October to maximize ROAS.

---

### 3. Architecture & Tools Questions

#### Q7: Describe the architecture of your dashboard and why you chose it.
**Answer**:  
We designed a decoupled BI architecture:
1. **Data & Analytics Engine**: Written in Python. It handles data cleaning, feature engineering, and SARIMAX/Linear Regression model fitting, exporting results to a flat `data.json` file.
2. **Front-End Dashboard**: Built using responsive HTML5, custom vanilla CSS (with glassmorphism theme and dark mode), and `Chart.js` for rendering animated, interactive visualizations.
This decoupled design is highly efficient: it eliminates the need for a running Python server (like Streamlit or Flask) in production, since the dashboard can run as a fast, static web app served from a CDN, loading pre-computed AI forecasts instantly.

#### Q8: How does the "Revenue Risk Simulator" on the dashboard help decision-makers?
**Answer**:  
The simulator lets executives run "What-If" scenarios. By moving the slider, they can simulate a sales decline (from 0% to 50%) due to market downturns or supply chain disruptions. 
The system calculates the exact projected sales reduction and compares it to the forecasted net profit. If the decline exceeds our profit buffer, it calculates and displays the resulting **Working Capital Deficit** in red. This provides immediate, visual feedback on the company's financial resilience.
