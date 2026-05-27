import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set style configurations for modern corporate look
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
plt.rcParams['axes.edgecolor'] = '#E2E8F0'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['xtick.color'] = '#64748B'
plt.rcParams['ytick.color'] = '#64748B'
plt.rcParams['grid.color'] = '#F1F5F9'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.linewidth'] = 0.5

# Premium Color Palette
COLORS = {
    'primary': '#4F46E5',     # Deep Indigo
    'secondary': '#64748B',   # Slate Gray
    'trend': '#F59E0B',       # Amber
    'success': '#10B981',     # Emerald
    'danger': '#EF4444',      # Coral Red
    'light_indigo': '#C7D2FE',
    'light_gray': '#F8FAFC',
    'shaded_risk': '#FEE2E2', # Light Red
    'shaded_upper': '#D1FAE5' # Light Green
}

def generate_plots():
    print("Generating BI visualizations...")
    processed_dir = os.path.join("data", "processed")
    images_dir = os.path.join("reports", "images")
    os.makedirs(images_dir, exist_ok=True)
    
    # ----------------------------------------------------
    # Plot 1: Monthly Sales Forecast (ARIMA + CI)
    # ----------------------------------------------------
    combined_path = os.path.join(processed_dir, "combined_sales_profit_forecast.csv")
    df_combined = pd.read_csv(combined_path, parse_dates=['Order Date'])
    
    # Split into historical and forecast
    hist_df = df_combined[df_combined['Type'] == 'Historical']
    fore_df = df_combined[df_combined['Type'] == 'Forecast']
    
    plt.figure(figsize=(12, 6), dpi=150)
    plt.plot(hist_df['Order Date'], hist_df['Sales'], color=COLORS['secondary'], label='Historical Monthly Sales', linewidth=2)
    plt.plot(fore_df['Order Date'], fore_df['ARIMA_Sales'], color=COLORS['primary'], label='ARIMA Baseline Forecast (FY 2021)', linewidth=2.5)
    
    # Shading confidence interval
    plt.fill_between(
        fore_df['Order Date'],
        fore_df['Sales_Lower'],
        fore_df['Sales_Upper'],
        color=COLORS['primary'],
        alpha=0.15,
        label='95% Confidence Interval (Revenue Risk Area)'
    )
    
    # Downside risk outline
    plt.plot(fore_df['Order Date'], fore_df['Sales_Lower'], color=COLORS['danger'], linestyle=':', alpha=0.7, label='Downside Risk Scenario (Worst Case)')
    
    # Styling
    plt.title('Monthly Sales Forecast: Historical Trends vs AI Prediction', fontsize=14, fontweight='bold', pad=15, color='#1E293B')
    plt.xlabel('Order Date', fontsize=11, labelpad=10, color='#475569')
    plt.ylabel('Monthly Revenue ($)', fontsize=11, labelpad=10, color='#475569')
    plt.grid(True)
    
    # Formatter for currency
    ax = plt.gca()
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    
    plt.legend(frameon=True, facecolor='white', edgecolor='#E2E8F0', loc='upper left')
    plt.tight_layout()
    plot1_path = os.path.join(images_dir, "sales_forecast.png")
    plt.savefig(plot1_path)
    plt.close()
    print(f"Saved Plot 1: {plot1_path}")
    
    # ----------------------------------------------------
    # Plot 2: Yearly Trend & Model Comparison
    # ----------------------------------------------------
    yearly_path = os.path.join(processed_dir, "forecasts_yearly.csv")
    df_yearly = pd.read_csv(yearly_path)
    
    hist_yr = df_yearly[df_yearly['Type'] == 'Historical']
    fore_yr = df_yearly[df_yearly['Type'] != 'Historical']
    
    plt.figure(figsize=(10, 5), dpi=150)
    
    # Draw bars for Historical
    bars = plt.bar(hist_yr['Year'], hist_yr['Sales'], color=COLORS['secondary'], alpha=0.7, width=0.5, label='Historical Sales')
    
    # Add forecasts for 2021
    arima_val = fore_yr.loc[fore_yr['Year'] == 2021, 'Sales'].values[0]
    lr_val = fore_yr.loc[fore_yr['Year'] == 2021, 'Sales_LR'].values[0]
    lower_val = fore_yr.loc[fore_yr['Year'] == 2021, 'Sales_Lower'].values[0]
    upper_val = fore_yr.loc[fore_yr['Year'] == 2021, 'Sales_Upper'].values[0]
    
    plt.bar(2021, arima_val, color=COLORS['primary'], width=0.5, label='ARIMA Projected Sales (FY 2021)')
    plt.plot([2020.7, 2021.3], [lr_val, lr_val], color=COLORS['trend'], linewidth=3.5, label='Linear Regression Projection')
    
    # Error bar for Risk Bounds
    plt.errorbar(2021, arima_val, yerr=[[arima_val - lower_val], [upper_val - arima_val]], 
                 fmt='none', ecolor=COLORS['danger'], capsize=6, elinewidth=2, label='Forecast Uncertainty (Risk Interval)')
    
    # Annotate bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 15000, 
                 f"${height/1000:.1f}k", ha='center', va='bottom', fontsize=9, color='#475569')
                 
    plt.text(2021, arima_val + 15000, f"${arima_val/1000:.1f}k", ha='center', va='bottom', fontsize=9, fontweight='bold', color=COLORS['primary'])
    
    plt.title('Yearly Sales Projection & Model Comparison (FY 2021)', fontsize=14, fontweight='bold', pad=15, color='#1E293B')
    plt.xlabel('Year', fontsize=11, labelpad=10, color='#475569')
    plt.ylabel('Annual Revenue ($)', fontsize=11, labelpad=10, color='#475569')
    plt.xticks(df_yearly['Year'])
    plt.grid(True, axis='y')
    
    ax = plt.gca()
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    plt.ylim(0, 1.4e6)
    
    plt.legend(frameon=True, facecolor='white', edgecolor='#E2E8F0', loc='upper left')
    plt.tight_layout()
    plot2_path = os.path.join(images_dir, "yearly_trend.png")
    plt.savefig(plot2_path)
    plt.close()
    print(f"Saved Plot 2: {plot2_path}")
    
    # ----------------------------------------------------
    # Plot 3: Retail Seasonality & Festival Impact
    # ----------------------------------------------------
    seasonal_path = os.path.join(processed_dir, "seasonal_summary.csv")
    df_seasonal = pd.read_csv(seasonal_path)
    
    # Calculate Average Sales per Transaction during seasons to see buying intensity
    df_seasonal['Avg_Ticket_Size'] = df_seasonal['Sales'] / df_seasonal['Transaction_Count']
    
    plt.figure(figsize=(10, 5), dpi=150)
    # Define custom colors for seasons
    season_colors = {
        'Holiday Rush': '#EF4444',       # Vibrant Red
        'Back-to-School': '#4F46E5',     # Deep Indigo
        'Summer Peak': '#F59E0B',        # Amber/Orange
        'Spring Reset': '#10B981',       # Emerald
        'Autumn Transition': '#8B5CF6',  # Violet
        'Winter Lull': '#64748B'         # Slate Gray
    }
    
    colors_list = [season_colors.get(s, '#3B82F6') for s in df_seasonal['Retail_Season']]
    
    # Barplot
    sns.barplot(data=df_seasonal, x='Retail_Season', y='Sales', palette=colors_list, hue='Retail_Season', legend=False)
    
    # Add ticket size as annotation or line plot on secondary axis
    ax = plt.gca()
    for p in ax.patches:
        height = p.get_height()
        ax.annotate(f"${height/1000:.1f}k",
                    (p.get_x() + p.get_width() / 2., height),
                    ha='center', va='center',
                    xytext=(0, 9),
                    textcoords='offset points',
                    fontsize=9, color='#475569')
                    
    plt.title('Retail Sales Performance by Seasonal Cycles (Cumulative 2017-2020)', fontsize=14, fontweight='bold', pad=15, color='#1E293B')
    plt.xlabel('Retail Season', fontsize=11, labelpad=10, color='#475569')
    plt.ylabel('Cumulative Sales ($)', fontsize=11, labelpad=10, color='#475569')
    plt.grid(True, axis='y')
    
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    plt.ylim(0, df_seasonal['Sales'].max() * 1.15)
    
    plt.tight_layout()
    plot3_path = os.path.join(images_dir, "seasonal_festival.png")
    plt.savefig(plot3_path)
    plt.close()
    print(f"Saved Plot 3: {plot3_path}")
    
    # ----------------------------------------------------
    # Plot 4: Product Category Performance Matrix
    # ----------------------------------------------------
    category_path = os.path.join(processed_dir, "category_summary.csv")
    df_cat = pd.read_csv(category_path)
    
    # Group by category to see overall totals
    df_cat_grouped = df_cat.groupby('Category').agg({'Sales': 'sum', 'Profit': 'sum'}).reset_index()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), dpi=150)
    
    # Sales breakdown pie or bar
    cat_colors = ['#F59E0B', '#10B981', '#4F46E5'] # Furniture, Office Supplies, Technology
    ax1.pie(df_cat_grouped['Sales'], labels=df_cat_grouped['Category'], autopct='%1.1f%%',
            startangle=90, colors=cat_colors, textprops={'fontsize': 10, 'color': '#1E293B'},
            wedgeprops={'edgecolor': 'white', 'linewidth': 1.5, 'antialiased': True})
    ax1.set_title('Share of Total Sales by Category', fontsize=12, fontweight='bold', color='#1E293B', pad=10)
    
    # Profitability Bar Chart
    df_cat_grouped['Margin'] = df_cat_grouped['Profit'] / df_cat_grouped['Sales'] * 100
    bars = ax2.bar(df_cat_grouped['Category'], df_cat_grouped['Profit'], color=cat_colors, alpha=0.8, width=0.4)
    
    # Add Margin Label
    for bar, margin in zip(bars, df_cat_grouped['Margin']):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 5000,
                 f"${height/1000:.1f}k\n(Margin: {margin:.1f}%)",
                 ha='center', va='bottom', fontsize=9, color='#475569')
                 
    ax2.set_title('Total Profit & Net Margin by Category', fontsize=12, fontweight='bold', color='#1E293B', pad=10)
    ax2.set_ylabel('Cumulative Profit ($)', fontsize=11, color='#475569')
    ax2.grid(True, axis='y')
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    ax2.set_ylim(0, df_cat_grouped['Profit'].max() * 1.25)
    
    plt.suptitle('Product Category Performance Matrix (2017-2020)', fontsize=15, fontweight='bold', y=0.98, color='#1E293B')
    plt.tight_layout()
    plot4_path = os.path.join(images_dir, "category_performance.png")
    plt.savefig(plot4_path)
    plt.close()
    print(f"Saved Plot 4: {plot4_path}")
    
    # ----------------------------------------------------
    # Plot 5: Profit-Loss Insights & Risk Breakdown
    # ----------------------------------------------------
    # Let's show profitability at sub-category level
    subcat_summary = df_cat.copy()
    subcat_summary['Margin'] = subcat_summary['Profit'] / subcat_summary['Sales'] * 100
    
    # Sort sub-categories by Profit
    subcat_summary = subcat_summary.sort_values('Profit', ascending=False)
    
    plt.figure(figsize=(12, 6), dpi=150)
    
    # Set positive/negative colors
    colors_list = [COLORS['success'] if x >= 0 else COLORS['danger'] for x in subcat_summary['Profit']]
    
    sns.barplot(data=subcat_summary, x='Profit', y='Sub-Category', palette=colors_list, hue='Sub-Category', legend=False)
    
    # Styling
    plt.title('Product Sub-Category Profitability Analysis (2017-2020)', fontsize=14, fontweight='bold', pad=15, color='#1E293B')
    plt.xlabel('Net Cumulative Profit/Loss ($)', fontsize=11, labelpad=10, color='#475569')
    plt.ylabel('Sub-Category', fontsize=11, color='#475569')
    plt.grid(True, axis='x')
    
    ax = plt.gca()
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    
    # Draw vertical line at 0
    plt.axvline(x=0, color='#64748B', linestyle='-', linewidth=1)
    
    plt.tight_layout()
    plot5_path = os.path.join(images_dir, "profit_loss_analysis.png")
    plt.savefig(plot5_path)
    plt.close()
    print(f"Saved Plot 5: {plot5_path}")
    
    print("All visualizations generated successfully.")

if __name__ == "__main__":
    generate_plots()
