import os
import json
import pandas as pd
import numpy as np

def clean_data_for_json(obj):
    """Recursively convert numpy types to standard python types for JSON serialization."""
    if isinstance(obj, dict):
        return {k: clean_data_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_data_for_json(x) for x in obj]
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(np.round(obj, 2))
    elif isinstance(obj, np.ndarray):
        return clean_data_for_json(obj.tolist())
    elif isinstance(obj, pd.Timestamp):
        return obj.strftime('%Y-%m-%d')
    elif pd.isna(obj):
        return None
    else:
        return obj

def run_export():
    print("Exporting dashboard data...")
    processed_dir = os.path.join("data", "processed")
    dashboard_dir = "dashboard"
    os.makedirs(dashboard_dir, exist_ok=True)
    
    # 1. Load data
    combined_df = pd.read_csv(os.path.join(processed_dir, "combined_sales_profit_forecast.csv"), parse_dates=['Order Date'])
    yearly_df = pd.read_csv(os.path.join(processed_dir, "forecasts_yearly.csv"))
    category_df = pd.read_csv(os.path.join(processed_dir, "category_summary.csv"))
    seasonal_df = pd.read_csv(os.path.join(processed_dir, "seasonal_summary.csv"))
    orders_df = pd.read_csv(os.path.join(processed_dir, "orders_clean.csv"), parse_dates=['Order Date'])
    
    # 2. Extract monthly time series data
    monthly_data = []
    for _, row in combined_df.iterrows():
        monthly_data.append({
            'date': row['Order Date'],
            'type': row['Type'],
            'sales_actual': row['Sales'] if row['Type'] == 'Historical' else None,
            'profit_actual': row['Profit'] if row['Type'] == 'Historical' else None,
            'sales_forecast': row['ARIMA_Sales'] if row['Type'] == 'Forecast' else None,
            'profit_forecast': row['ARIMA_Profit'] if row['Type'] == 'Forecast' else None,
            'sales_lr': row['LR_Sales'] if row['Type'] == 'Forecast' else None,
            'sales_lower': row['Sales_Lower'],
            'sales_upper': row['Sales_Upper'],
            'profit_lower': row['Profit_Lower'],
            'profit_upper': row['Profit_Upper']
        })
        
    # 3. Extract yearly forecast data
    yearly_data = []
    for _, row in yearly_df.iterrows():
        yearly_data.append({
            'year': int(row['Year']),
            'type': row['Type'],
            'sales': row['Sales'],
            'profit': row['Profit'],
            'sales_lr': row['Sales_LR'],
            'sales_lower': row['Sales_Lower'],
            'sales_upper': row['Sales_Upper']
        })
        
    # 4. Extract Category performance data
    cat_summary = {}
    for cat in category_df['Category'].unique():
        cat_df = category_df[category_df['Category'] == cat]
        subcats = []
        for _, row in cat_df.iterrows():
            subcats.append({
                'sub_category': row['Sub-Category'],
                'sales': row['Sales'],
                'profit': row['Profit'],
                'margin': row['Profit_Margin'] * 100
            })
            
        cat_summary[cat] = {
            'sales': float(cat_df['Sales'].sum()),
            'profit': float(cat_df['Profit'].sum()),
            'margin': float(cat_df['Profit'].sum() / cat_df['Sales'].sum() * 100),
            'sub_categories': subcats
        }
        
    # 5. Extract seasonal data
    seasonal_data = []
    for _, row in seasonal_df.iterrows():
        seasonal_data.append({
            'season': row['Retail_Season'],
            'sales': row['Sales'],
            'profit': row['Profit'],
            'margin': row['Profit_Margin'] * 100,
            'transactions': int(row['Transaction_Count'])
        })
        
    # 6. KPI Summaries & Risk Metrics
    sales_2020 = float(combined_df[combined_df['Order Date'].dt.year == 2020]['Sales'].sum())
    profit_2020 = float(combined_df[combined_df['Order Date'].dt.year == 2020]['Profit'].sum())
    
    fore_2021 = yearly_df[yearly_df['Year'] == 2021].iloc[0]
    sales_2021 = float(fore_2021['Sales'])
    profit_2021 = float(fore_2021['Profit'])
    sales_2021_lower = float(fore_2021['Sales_Lower'])
    sales_2021_upper = float(fore_2021['Sales_Upper'])
    
    sales_growth = ((sales_2021 - sales_2020) / sales_2020) * 100
    profit_growth = ((profit_2021 - profit_2020) / profit_2020) * 100
    
    # Revenue at Risk (Expected sales minus Downside Scenario)
    revenue_at_risk = sales_2021 - sales_2021_lower
    
    # Profit loss insights (Transaction Level losses)
    unprofitable = orders_df[orders_df['Profit'] < 0]
    unprofitable_list = []
    # Top 5 loss making sub-categories
    unprofitable_sub = unprofitable.groupby('Sub-Category').agg({'Profit': 'sum', 'Sales': 'sum'}).reset_index()
    unprofitable_sub = unprofitable_sub.sort_values('Profit').head(5) # Most negative first
    
    for _, row in unprofitable_sub.iterrows():
        unprofitable_list.append({
            'sub_category': row['Sub-Category'],
            'loss': float(row['Profit']),
            'sales': float(row['Sales'])
        })
        
    risk_insights = {
        'total_loss_amount': float(unprofitable['Profit'].sum()),
        'loss_transaction_count': int(unprofitable.shape[0]),
        'loss_count_ratio': float(unprofitable.shape[0] / orders_df.shape[0] * 100),
        'loss_sales_ratio': float(unprofitable['Sales'].sum() / orders_df['Sales'].sum() * 100),
        'top_loss_subcategories': unprofitable_list
    }
    
    kpis = {
        'sales_2020': sales_2020,
        'profit_2020': profit_2020,
        'margin_2020': (profit_2020 / sales_2020) * 100,
        'sales_2021_forecast': sales_2021,
        'profit_2021_forecast': profit_2021,
        'margin_2021_forecast': (profit_2021 / sales_2021) * 100,
        'sales_2021_lower': sales_2021_lower,
        'sales_2021_upper': sales_2021_upper,
        'sales_growth_pct': sales_growth,
        'profit_growth_pct': profit_growth,
        'revenue_at_risk': revenue_at_risk,
        'risk_ratio_pct': (revenue_at_risk / sales_2021) * 100
    }
    
    dashboard_data = {
        'kpis': kpis,
        'monthly_series': monthly_data,
        'yearly_series': yearly_data,
        'categories': cat_summary,
        'seasons': seasonal_data,
        'risk_insights': risk_insights
    }
    
    # Serialize to clean json
    clean_json_data = clean_data_for_json(dashboard_data)
    
    output_path = os.path.join(dashboard_dir, "data.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(clean_json_data, f, indent=4)
        
    print(f"Successfully exported dashboard data to {output_path}")

if __name__ == "__main__":
    run_export()
