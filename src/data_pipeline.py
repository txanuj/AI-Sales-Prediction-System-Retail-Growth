import os
import pandas as pd
import numpy as np

def run_pipeline():
    print("Starting data preprocessing pipeline...")
    
    # Paths
    raw_path = os.path.join("data", "raw", "superstore.csv")
    processed_dir = os.path.join("data", "processed")
    os.makedirs(processed_dir, exist_ok=True)
    
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw dataset not found at {raw_path}. Run download_data.py first.")
        
    # Load dataset
    print(f"Loading raw dataset from {raw_path}...")
    df = pd.read_csv(raw_path, encoding='windows-1252')
    
    # Strip spaces from column names and string columns
    df.columns = df.columns.str.strip()
    
    # Convert dates to datetime
    print("Formatting date fields...")
    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True)
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], dayfirst=True)
    
    # Sort by Order Date
    df = df.sort_values('Order Date').reset_index(drop=True)
    
    # Create auxiliary fields
    df['Year'] = df['Order Date'].dt.year
    df['Month'] = df['Order Date'].dt.month
    df['Quarter'] = df['Order Date'].dt.quarter
    
    # Create retail-specific seasons
    # Retailers have distinct cycles:
    # 1. Holiday Rush (Nov-Dec): Peak sales, high traffic.
    # 2. Back-to-School (Aug-Sep): Secondary peak, supply/office materials focus.
    # 3. Summer Peak (Jun-Jul): Outdoor, promotional sales.
    # 4. Spring Reset (Mar-May): Stable growth.
    # 5. Winter Lull (Jan-Feb): Post-holiday clearance, low sales.
    # 6. Autumn Transition (Oct): Preparation for holiday sales.
    
    def classify_retail_season(month):
        if month in [11, 12]:
            return "Holiday Rush"
        elif month in [8, 9]:
            return "Back-to-School"
        elif month in [6, 7]:
            return "Summer Peak"
        elif month in [3, 4, 5]:
            return "Spring Reset"
        elif month in [1, 2]:
            return "Winter Lull"
        else:
            return "Autumn Transition"
            
    df['Retail_Season'] = df['Month'].apply(classify_retail_season)
    df['Is_Holiday_Rush'] = df['Month'].apply(lambda x: 1 if x in [11, 12] else 0)
    df['Is_Back_to_School'] = df['Month'].apply(lambda x: 1 if x in [8, 9] else 0)
    
    # Profit Margin
    # Handle sales == 0 safely (though unlikely in Superstore)
    df['Profit_Margin'] = np.where(df['Sales'] > 0, df['Profit'] / df['Sales'], 0)
    
    # Processing missing values in essential fields
    missing_sales = df['Sales'].isnull().sum()
    missing_profit = df['Profit'].isnull().sum()
    print(f"Missing Sales: {missing_sales}, Missing Profit: {missing_profit}")
    
    # Drop rows where Sales or Profit is missing (if any)
    df = df.dropna(subset=['Sales', 'Profit'])
    
    # Save clean orders table
    clean_orders_path = os.path.join(processed_dir, "orders_clean.csv")
    df.to_csv(clean_orders_path, index=False)
    print(f"Saved cleaned orders to {clean_orders_path} (Shape: {df.shape})")
    
    # 1. Monthly Aggegation (Time Series)
    # Group by Period and convert back to timestamp to avoid pandas resample versions conflict
    print("Generating monthly and yearly aggregations...")
    monthly_df = df.groupby(df['Order Date'].dt.to_period('M')).agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum',
        'Discount': 'mean'
    }).reset_index()
    monthly_df['Order Date'] = monthly_df['Order Date'].dt.to_timestamp()
    monthly_df['Profit_Margin'] = np.where(monthly_df['Sales'] > 0, monthly_df['Profit'] / monthly_df['Sales'], 0)
    
    # Save monthly dataset
    monthly_path = os.path.join(processed_dir, "monthly_sales.csv")
    monthly_df.to_csv(monthly_path, index=False)
    print(f"Saved monthly sales data to {monthly_path} (Shape: {monthly_df.shape})")
    
    # 2. Yearly Aggregation
    yearly_df = df.groupby('Year').agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum',
        'Discount': 'mean'
    }).reset_index()
    yearly_df['Profit_Margin'] = np.where(yearly_df['Sales'] > 0, yearly_df['Profit'] / yearly_df['Sales'], 0)
    
    # Save yearly dataset
    yearly_path = os.path.join(processed_dir, "yearly_sales.csv")
    yearly_df.to_csv(yearly_path, index=False)
    print(f"Saved yearly sales data to {yearly_path}")
    
    # 3. Category & Sub-Category Summary
    category_df = df.groupby(['Category', 'Sub-Category']).agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum',
        'Profit_Margin': 'mean'
    }).reset_index().sort_values(['Category', 'Sales'], ascending=[True, False])
    
    category_path = os.path.join(processed_dir, "category_summary.csv")
    category_df.to_csv(category_path, index=False)
    print(f"Saved category summary to {category_path}")
    
    # 4. Seasonal & Holiday Sales Summary
    seasonal_df = df.groupby('Retail_Season').agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum',
        'Profit_Margin': 'mean',
        'Order ID': 'count'
    }).rename(columns={'Order ID': 'Transaction_Count'}).reset_index().sort_values('Sales', ascending=False)
    
    seasonal_path = os.path.join(processed_dir, "seasonal_summary.csv")
    seasonal_df.to_csv(seasonal_path, index=False)
    print(f"Saved seasonal summary to {seasonal_path}")
    
    # 5. Profit-Loss Insights (Transaction Level)
    # Identifying unprofitable orders and risk
    unprofitable = df[df['Profit'] < 0]
    unprofitable_summary = {
        'total_loss': float(unprofitable['Profit'].sum()),
        'loss_count': int(unprofitable.shape[0]),
        'loss_ratio_count': float(unprofitable.shape[0] / df.shape[0]),
        'loss_ratio_sales': float(unprofitable['Sales'].sum() / df['Sales'].sum())
    }
    print(f"Profit-Loss Risk: Unprofitable transactions make up {unprofitable_summary['loss_ratio_count']:.1%} of sales volume.")
    
    print("Data pipeline execution finished successfully.")

if __name__ == "__main__":
    run_pipeline()
