"""
Task 4: Micro-Level & Unit Economics Analysis
- Model-level insights
- Capacity analysis
- Cost & duty structure anomalies
"""

import pandas as pd
import numpy as np
import sqlite3
import sys
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

sys.path.append(str(Path(__file__).parent))
from utils.config import *

def load_data():
    """Load enhanced data"""
    print(f"📂 Loading enhanced data from: {PROCESSED_DATA_DIR / 'enhanced_trade_data.csv'}")
    df = pd.read_csv(PROCESSED_DATA_DIR / 'enhanced_trade_data.csv')
    return df

def model_level_analysis(df):
    """Analyze Quantity vs Unit Price per model per year"""
    print("\n🔍 TASK 4.1: MODEL-LEVEL INSIGHTS")
    print("=" * 70)
    
    # Filter records with model information
    df_models = df[df['has_model_info']].copy()
    
    if len(df_models) == 0:
        print("⚠️  No model information available")
        return None
    
    # Model-year analysis
    model_year_analysis = df_models.groupby(['model_name', 'model_number', 'year']).agg({
        'quantity': 'sum',
        'unit_price_inr': 'mean',
        'unit_price_inr': ['min', 'max'],
        'landed_cost_per_unit': 'mean',
        'grand_total_inr': 'sum',
        'supplier_name_clean': 'nunique'
    }).round(2)
    
    model_year_analysis.columns = [
        'total_quantity',
        'avg_unit_price_inr',
        'min_unit_price_inr',
        'max_unit_price_inr',
        'avg_landed_cost_per_unit',
        'total_value_inr',
        'unique_suppliers'
    ]
    
    # Top models by volume
    top_models_volume = df_models.groupby('model_name').agg({
        'quantity': 'sum',
        'unit_price_inr': 'mean',
        'grand_total_inr': 'sum'
    }).sort_values('quantity', ascending=False).head(20)
    
    print("\n🏆 Top 20 Models by Volume:")
    print(top_models_volume)
    
    # Price comparison across suppliers for same model
    print("\n💰 Price Variation Analysis (Same Model, Different Suppliers):")
    
    model_price_variation = df_models.groupby('model_name').agg({
        'unit_price_inr': ['mean', 'std', 'min', 'max'],
        'supplier_name_clean': 'nunique'
    }).round(2)
    
    model_price_variation.columns = ['avg_price', 'std_dev', 'min_price', 'max_price', 'supplier_count']
    model_price_variation['price_range'] = model_price_variation['max_price'] - model_price_variation['min_price']
    model_price_variation['price_variation_pct'] = (
        (model_price_variation['std_dev'] / model_price_variation['avg_price']) * 100
    ).round(2)
    
    high_variation = model_price_variation[model_price_variation['supplier_count'] > 1].sort_values(
        'price_variation_pct', ascending=False
    ).head(15)
    
    print("\n⚠️  Models with High Price Variation (Multiple Suppliers):")
    print(high_variation)
    
    # Save analysis
    model_analysis_file = OUTPUT_DIR / 'model_level_analysis.csv'
    top_models_volume.to_csv(model_analysis_file)
    print(f"\n✅ Model analysis saved to: {model_analysis_file}")
    
    return model_year_analysis

def capacity_analysis(df):
    """Analyze which capacities drive highest volume"""
    print("\n🔍 TASK 4.2: CAPACITY ANALYSIS")
    print("=" * 70)
    
    # Filter records with capacity information
    df_capacity = df[df['has_capacity_info']].copy()
    
    if len(df_capacity) == 0:
        print("⚠️  No capacity information available")
        return None
    
    # Capacity-wise aggregation
    capacity_analysis = df_capacity.groupby('capacity').agg({
        'quantity': 'sum',
        'unit_price_inr': 'mean',
        'landed_cost_per_unit': 'mean',
        'grand_total_inr': 'sum',
        'category': lambda x: x.value_counts().index[0]  # Most common category
    }).sort_values('quantity', ascending=False).round(2)
    
    capacity_analysis.columns = [
        'total_quantity',
        'avg_unit_price_inr',
        'avg_landed_cost_per_unit',
        'total_value_inr',
        'primary_category'
    ]
    
    print("\n📦 Top Capacities by Volume:")
    print(capacity_analysis.head(20))
    
    # Capacity by category
    print("\n📊 Capacity Distribution by Category:")
    capacity_category = pd.crosstab(
        df_capacity['capacity'], 
        df_capacity['category'], 
        values=df_capacity['quantity'], 
        aggfunc='sum'
    )
    
    print(capacity_category.head(20))
    
    # Save analysis
    capacity_file = OUTPUT_DIR / 'capacity_analysis.csv'
    capacity_analysis.to_csv(capacity_file)
    print(f"\n✅ Capacity analysis saved to: {capacity_file}")
    
    return capacity_analysis

def cost_duty_structure_analysis(df):
    """Analyze cost structure and flag exceptional duty structures"""
    print("\n🔍 TASK 4.3: COST & DUTY STRUCTURE ANALYSIS")
    print("=" * 70)
    
    # Duty structure statistics
    print("\n📊 Duty Structure Statistics:")
    duty_stats = {
        'Mean Duty %': df['duty_percentage'].mean(),
        'Median Duty %': df['duty_percentage'].median(),
        'Std Dev': df['duty_percentage'].std(),
        'Min Duty %': df['duty_percentage'].min(),
        'Max Duty %': df['duty_percentage'].max(),
        'Q1 (25%)': df['duty_percentage'].quantile(0.25),
        'Q3 (75%)': df['duty_percentage'].quantile(0.75)
    }
    
    for metric, value in duty_stats.items():
        print(f"   {metric}: {value:.2f}%")
    
    # Cost structure by category
    print("\n💰 Cost Structure by Category:")
    cost_by_category = df.groupby('category').agg({
        'unit_price_inr': 'mean',
        'duty_percentage': 'mean',
        'landed_cost_per_unit': 'mean',
        'grand_total_inr': 'sum'
    }).sort_values('grand_total_inr', ascending=False).round(2)
    
    cost_by_category.columns = [
        'avg_unit_price_inr',
        'avg_duty_pct',
        'avg_landed_cost_per_unit',
        'total_value_inr'
    ]
    
    print(cost_by_category)
    
    # Flag anomalies
    anomalies_df = df[df['anomaly_flag']].copy()
    
    print(f"\n🚩 Anomalies Detected: {len(anomalies_df)} records ({len(anomalies_df)/len(df)*100:.2f}%)")
    
    if len(anomalies_df) > 0:
        print("\n📋 Anomaly Summary:")
        
        # High duty transactions
        high_duty = anomalies_df[anomalies_df['anomaly_reason'].str.contains('High_Duty', na=False)]
        print(f"\n   High Duty (>50%): {len(high_duty)} records")
        if len(high_duty) > 0:
            print("   Top cases:")
            print(high_duty[['goods_description', 'duty_percentage', 'grand_total_inr']].head(5).to_string())
        
        # Unusual landed costs
        high_cost = anomalies_df[anomalies_df['anomaly_reason'].str.contains('High_Landed_Cost', na=False)]
        print(f"\n   Exceptional Landed Cost: {len(high_cost)} records")
        if len(high_cost) > 0:
            print("   Top cases:")
            print(high_cost[['goods_description', 'landed_cost_per_unit', 'grand_total_inr']].head(5).to_string())
    
    # Save analysis
    cost_file = OUTPUT_DIR / 'cost_duty_structure.csv'
    cost_by_category.to_csv(cost_file)
    
    anomaly_file = OUTPUT_DIR / 'flagged_anomalies.csv'
    anomalies_df.to_csv(anomaly_file, index=False)
    
    print(f"\n✅ Cost structure analysis saved to: {cost_file}")
    print(f"✅ Flagged anomalies saved to: {anomaly_file}")
    
    return cost_by_category, anomalies_df

def landed_cost_per_unit_analysis(df):
    """Detailed landed cost per unit analysis"""
    print("\n💹 TASK 4.4: LANDED COST PER UNIT ANALYSIS")
    print("=" * 70)
    
    # Remove infinite and NaN values
    df_valid = df[df['landed_cost_per_unit'].notna() & np.isfinite(df['landed_cost_per_unit'])].copy()
    
    print("\n📊 Landed Cost Per Unit Statistics:")
    lc_stats = {
        'Mean': df_valid['landed_cost_per_unit'].mean(),
        'Median': df_valid['landed_cost_per_unit'].median(),
        'Std Dev': df_valid['landed_cost_per_unit'].std(),
        'Min': df_valid['landed_cost_per_unit'].min(),
        'Max': df_valid['landed_cost_per_unit'].max(),
        'Q1 (25%)': df_valid['landed_cost_per_unit'].quantile(0.25),
        'Q3 (75%)': df_valid['landed_cost_per_unit'].quantile(0.75)
    }
    
    for metric, value in lc_stats.items():
        print(f"   {metric}: ₹{value:,.2f}")
    
    # Landed cost by category
    print("\n📦 Landed Cost Per Unit by Category:")
    lc_by_cat = df_valid.groupby('category').agg({
        'landed_cost_per_unit': ['mean', 'median', 'std', 'min', 'max'],
        'quantity': 'sum'
    }).round(2)
    
    print(lc_by_cat)
    
    # Landed cost by material type
    print("\n🔨 Landed Cost Per Unit by Material Type:")
    lc_by_material = df_valid[df_valid['material_type'].notna()].groupby('material_type').agg({
        'landed_cost_per_unit': ['mean', 'median', 'count'],
        'grand_total_inr': 'sum'
    }).round(2)
    
    print(lc_by_material)
    
    return df_valid

def main():
    """Main unit economics pipeline"""
    print("=" * 70)
    print("🚀 TASK 4: MICRO-LEVEL & UNIT ECONOMICS ANALYSIS")
    print("=" * 70)
    
    # Load data
    df = load_data()
    
    # Model-level analysis
    model_analysis = model_level_analysis(df)
    
    # Capacity analysis
    capacity_analysis_result = capacity_analysis(df)
    
    # Cost & duty structure
    cost_structure, anomalies = cost_duty_structure_analysis(df)
    
    # Landed cost analysis
    lc_analysis = landed_cost_per_unit_analysis(df)
    
    print("\n" + "=" * 70)
    print("✅ UNIT ECONOMICS ANALYSIS COMPLETE!")
    print("=" * 70)

if __name__ == "__main__":
    main()
