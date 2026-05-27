import os
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.statespace.sarimax import SARIMAX

def calculate_metrics(actual, predicted):
    # Filter out zeros to avoid division by zero in MAPE
    mask = actual > 0
    actual_m = actual[mask]
    predicted_m = predicted[mask]
    
    mae = np.mean(np.abs(actual_m - predicted_m))
    rmse = np.sqrt(np.mean((actual_m - predicted_m)**2))
    mape = np.mean(np.abs((actual_m - predicted_m) / actual_m)) * 100
    return mae, rmse, mape

def run_forecasting():
    print("Initializing forecasting engine...")
    processed_dir = os.path.join("data", "processed")
    
    # Load clean monthly sales data
    monthly_path = os.path.join(processed_dir, "monthly_sales.csv")
    monthly_df = pd.read_csv(monthly_path, parse_dates=['Order Date'])
    
    # Set Date as index and enforce frequency
    monthly_df = monthly_df.set_index('Order Date').asfreq('MS')
    
    # Total monthly observations
    N = len(monthly_df)
    print(f"Loaded {N} months of historical data.")
    
    # ----------------------------------------------------
    # 1. Total Sales Forecasting (ARIMA & Linear Regression)
    # ----------------------------------------------------
    sales_series = monthly_df['Sales']
    
    # Linear Regression Trend Model
    t = np.arange(1, N + 1).reshape(-1, 1)
    lr_model = LinearRegression()
    lr_model.fit(t, sales_series)
    
    # Predict Historical
    lr_historical = lr_model.predict(t)
    
    # Forecast 12 Months Ahead (Jan 2021 - Dec 2021)
    future_t = np.arange(N + 1, N + 13).reshape(-1, 1)
    lr_forecast = lr_model.predict(future_t)
    
    # ARIMA Model
    # We use SARIMAX(1, 1, 1)x(1, 1, 1, 12)
    # This captures both the local trends and the 12-month seasonality of Superstore
    print("Fitting SARIMAX(1, 1, 1)x(1, 1, 1, 12) for Total Sales...")
    # Using enforce_stationarity=False, enforce_invertibility=False for numerical stability with small dataset
    arima_model = SARIMAX(sales_series, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                          enforce_stationarity=False, enforce_invertibility=False)
    arima_results = arima_model.fit(disp=False)
    
    # Historical Fit (In-sample)
    arima_historical = arima_results.fittedvalues
    # For first month or differenced months, fitted values might be 0, copy actual
    arima_historical.iloc[0:13] = sales_series.iloc[0:13] # Seasonal differencing starts at 12
    
    # Forecast 12 Months
    arima_forecast_obj = arima_results.get_forecast(steps=12)
    arima_forecast = arima_forecast_obj.predicted_mean
    
    # Confidence Intervals for Risk Analysis
    conf_int = arima_forecast_obj.conf_int(alpha=0.05)  # 95% CI
    lower_ci = conf_int.iloc[:, 0].apply(lambda x: max(0, x)) # Clamping sales to positive values
    upper_ci = conf_int.iloc[:, 1]
    
    # Evaluate Models
    lr_mae, lr_rmse, lr_mape = calculate_metrics(sales_series, lr_historical)
    arima_mae, arima_rmse, arima_mape = calculate_metrics(sales_series, arima_historical)
    
    print(f"Model Evaluation Metrics (Sales Historical Fit):")
    print(f"  Linear Regression: MAE={lr_mae:.2f}, RMSE={lr_rmse:.2f}, MAPE={lr_mape:.2f}%")
    print(f"  ARIMA (SARIMAX):   MAE={arima_mae:.2f}, RMSE={arima_rmse:.2f}, MAPE={arima_mape:.2f}%")
    
    # Create Forecast DataFrame
    future_dates = pd.date_range(start=monthly_df.index[-1] + pd.DateOffset(months=1), periods=12, freq='MS')
    
    forecast_df = pd.DataFrame(index=future_dates)
    forecast_df['Order Date'] = forecast_df.index
    forecast_df['LR_Forecast'] = lr_forecast
    forecast_df['ARIMA_Forecast'] = arima_forecast.values
    forecast_df['Downside_Risk_95'] = lower_ci.values
    forecast_df['Upside_Opportunity_95'] = upper_ci.values
    
    # Save monthly forecast
    forecast_df_path = os.path.join(processed_dir, "forecasts_monthly.csv")
    forecast_df.to_csv(forecast_df_path, index=False)
    print(f"Saved monthly forecast to {forecast_df_path}")
    
    # ----------------------------------------------------
    # 2. Total Profit Forecasting (SARIMAX)
    # ----------------------------------------------------
    print("Fitting SARIMAX for Total Profit...")
    profit_series = monthly_df['Profit']
    arima_profit_model = SARIMAX(profit_series, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                                 enforce_stationarity=False, enforce_invertibility=False)
    arima_profit_results = arima_profit_model.fit(disp=False)
    arima_profit_historical = arima_profit_results.fittedvalues
    arima_profit_historical.iloc[0:13] = profit_series.iloc[0:13]
    
    arima_profit_forecast_obj = arima_profit_results.get_forecast(steps=12)
    arima_profit_forecast = arima_profit_forecast_obj.predicted_mean
    profit_conf_int = arima_profit_forecast_obj.conf_int(alpha=0.05)
    
    # Merge Profit forecast into monthly forecast dataframe
    forecast_df['Profit_Forecast'] = arima_profit_forecast.values
    forecast_df['Profit_Downside_95'] = profit_conf_int.iloc[:, 0].values
    forecast_df['Profit_Upside_95'] = profit_conf_int.iloc[:, 1].values
    forecast_df.to_csv(forecast_df_path, index=False)
    
    # Save combined historical + forecast file for easier dashboard plotting
    historical_plot_df = monthly_df.reset_index()[['Order Date', 'Sales', 'Profit']].copy()
    historical_plot_df['Type'] = 'Historical'
    historical_plot_df['ARIMA_Sales'] = historical_plot_df['Sales']
    historical_plot_df['ARIMA_Profit'] = historical_plot_df['Profit']
    historical_plot_df['LR_Sales'] = historical_plot_df['Sales']
    historical_plot_df['Sales_Lower'] = historical_plot_df['Sales']
    historical_plot_df['Sales_Upper'] = historical_plot_df['Sales']
    historical_plot_df['Profit_Lower'] = historical_plot_df['Profit']
    historical_plot_df['Profit_Upper'] = historical_plot_df['Profit']
    
    future_plot_df = pd.DataFrame({
        'Order Date': forecast_df['Order Date'],
        'Sales': np.nan,
        'Profit': np.nan,
        'Type': 'Forecast',
        'ARIMA_Sales': forecast_df['ARIMA_Forecast'],
        'ARIMA_Profit': forecast_df['Profit_Forecast'],
        'LR_Sales': forecast_df['LR_Forecast'],
        'Sales_Lower': forecast_df['Downside_Risk_95'],
        'Sales_Upper': forecast_df['Upside_Opportunity_95'],
        'Profit_Lower': forecast_df['Profit_Downside_95'],
        'Profit_Upper': forecast_df['Profit_Upside_95']
    })
    
    combined_plot_df = pd.concat([historical_plot_df, future_plot_df], ignore_index=True)
    combined_plot_path = os.path.join(processed_dir, "combined_sales_profit_forecast.csv")
    combined_plot_df.to_csv(combined_plot_path, index=False)
    print(f"Saved combined plot dataset to {combined_plot_path}")
    
    # ----------------------------------------------------
    # 3. Category-Wise Forecasting (ARIMA)
    # ----------------------------------------------------
    print("Running forecasting for individual Product Categories...")
    orders_clean_path = os.path.join(processed_dir, "orders_clean.csv")
    orders_df = pd.read_csv(orders_clean_path, parse_dates=['Order Date'])
    
    categories = orders_df['Category'].unique()
    cat_forecast_list = []
    
    for cat in categories:
        print(f"  Processing category: {cat}")
        cat_df = orders_df[orders_df['Category'] == cat]
        
        # Resample monthly
        cat_monthly = cat_df.groupby(cat_df['Order Date'].dt.to_period('M')).agg({
            'Sales': 'sum',
            'Profit': 'sum'
        }).reset_index()
        cat_monthly['Order Date'] = cat_monthly['Order Date'].dt.to_timestamp()
        cat_monthly = cat_monthly.set_index('Order Date').asfreq('MS', fill_value=0)
        
        # Fit SARIMAX
        cat_sales_series = cat_monthly['Sales']
        cat_model = SARIMAX(cat_sales_series, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                            enforce_stationarity=False, enforce_invertibility=False)
        cat_results = cat_model.fit(disp=False)
        cat_forecast = cat_results.forecast(steps=12)
        
        # Fit SARIMAX for Profit
        cat_profit_series = cat_monthly['Profit']
        cat_profit_model = SARIMAX(cat_profit_series, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                                   enforce_stationarity=False, enforce_invertibility=False)
        cat_profit_results = cat_profit_model.fit(disp=False)
        cat_profit_forecast = cat_profit_results.forecast(steps=12)
        
        # Save to list
        for i in range(12):
            f_date = future_dates[i]
            cat_forecast_list.append({
                'Category': cat,
                'Order Date': f_date,
                'Sales_Forecast': max(0, cat_forecast.iloc[i]),
                'Profit_Forecast': cat_profit_forecast.iloc[i]
            })
            
    cat_forecast_df = pd.DataFrame(cat_forecast_list)
    cat_forecast_path = os.path.join(processed_dir, "forecasts_category.csv")
    cat_forecast_df.to_csv(cat_forecast_path, index=False)
    print(f"Saved category forecasts to {cat_forecast_path}")
    
    # ----------------------------------------------------
    # 4. Yearly Projections (Historical + Forecast)
    # ----------------------------------------------------
    print("Generating yearly projections...")
    yearly_sales_path = os.path.join(processed_dir, "yearly_sales.csv")
    yearly_df = pd.read_csv(yearly_sales_path)
    
    # Summarize forecasted year 2021
    forecast_2021_sales_lr = forecast_df['LR_Forecast'].sum()
    forecast_2021_sales_arima = forecast_df['ARIMA_Forecast'].sum()
    forecast_2021_profit_arima = forecast_df['Profit_Forecast'].sum()
    forecast_2021_sales_lower = forecast_df['Downside_Risk_95'].sum()
    forecast_2021_sales_upper = forecast_df['Upside_Opportunity_95'].sum()
    
    # Append 2021 projections to yearly data
    yearly_proj_list = []
    for idx, row in yearly_df.iterrows():
        yearly_proj_list.append({
            'Year': int(row['Year']),
            'Sales': float(row['Sales']),
            'Profit': float(row['Profit']),
            'Type': 'Historical',
            'Sales_LR': float(row['Sales']),
            'Sales_Lower': float(row['Sales']),
            'Sales_Upper': float(row['Sales'])
        })
        
    # Append ARIMA projection
    yearly_proj_list.append({
        'Year': 2021,
        'Sales': float(forecast_2021_sales_arima),
        'Profit': float(forecast_2021_profit_arima),
        'Type': 'ARIMA Forecast',
        'Sales_LR': float(forecast_2021_sales_lr),
        'Sales_Lower': float(forecast_2021_sales_lower),
        'Sales_Upper': float(forecast_2021_sales_upper)
    })
    
    yearly_proj_df = pd.DataFrame(yearly_proj_list)
    yearly_proj_path = os.path.join(processed_dir, "forecasts_yearly.csv")
    yearly_proj_df.to_csv(yearly_proj_path, index=False)
    print(f"Saved yearly projections to {yearly_proj_path}")
    
    # ----------------------------------------------------
    # 5. Revenue Risk Analysis Summarization
    # ----------------------------------------------------
    print("\nREVENUE RISK ANALYSIS SUMMARY (FY 2021):")
    total_sales_2020 = monthly_df.loc['2020', 'Sales'].sum()
    total_profit_2020 = monthly_df.loc['2020', 'Profit'].sum()
    
    growth_arima = (forecast_2021_sales_arima - total_sales_2020) / total_sales_2020 * 100
    downside_pct = (forecast_2021_sales_lower - forecast_2021_sales_arima) / forecast_2021_sales_arima * 100
    upside_pct = (forecast_2021_sales_upper - forecast_2021_sales_arima) / forecast_2021_sales_arima * 100
    
    print(f"  Historical 2020 Sales: ${total_sales_2020:,.2f}")
    print(f"  Forecasted 2021 Sales (ARIMA Baseline): ${forecast_2021_sales_arima:,.2f} ({growth_arima:+.1f}% Growth)")
    print(f"  Downside Risk Scenario (Worst Case - 95% CI): ${forecast_2021_sales_lower:,.2f} ({downside_pct:.1f}% vs Baseline)")
    print(f"  Upside Opportunity Scenario (Best Case - 95% CI): ${forecast_2021_sales_upper:,.2f} ({upside_pct:+.1f}% vs Baseline)")
    print(f"  Expected 2021 Profit: ${forecast_2021_profit_arima:,.2f}")
    print("Forecasting Engine run completed.")

if __name__ == "__main__":
    run_forecasting()
