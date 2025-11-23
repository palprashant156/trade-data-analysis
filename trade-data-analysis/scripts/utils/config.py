"""
Configuration file for Trade Data Analysis Pipeline
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
DATABASE_DIR = DATA_DIR / 'database'
SQL_DIR = PROJECT_ROOT / 'sql'
OUTPUT_DIR = PROJECT_ROOT / 'output'

# Create directories if they don't exist
for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, DATABASE_DIR, OUTPUT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# File paths
RAW_DATA_FILE = RAW_DATA_DIR / 'Sample_Data_2.xlsx'
CLEANED_DATA_FILE = PROCESSED_DATA_DIR / 'cleaned_trade_data.csv'
DATABASE_FILE = DATABASE_DIR / 'trade_data.db'

# Unit standardization mapping
UNIT_MAPPING = {
    'nos': 'PCS',
    'no': 'PCS',
    'pcs': 'PCS',
    'pc': 'PCS',
    'piece': 'PCS',
    'pieces': 'PCS',
    'units': 'PCS',
    'unit': 'PCS',
    'kgs': 'KG',
    'kg': 'KG',
    'kilogram': 'KG',
    'kilograms': 'KG',
    'mt': 'MT',
    'ton': 'MT',
    'tons': 'MT',
    'ltr': 'L',
    'litre': 'L',
    'litres': 'L',
    'liters': 'L',
    'liter': 'L',
    'set': 'SET',
    'sets': 'SET',
    'box': 'BOX',
    'boxes': 'BOX',
    'carton': 'CARTON',
    'cartons': 'CARTON'
}

# Category mapping based on HSN codes and keywords
CATEGORY_MAPPING = {
    'Electronics': ['electronic', 'mobile', 'phone', 'computer', 'laptop', 'tablet', 'chip', 'circuit'],
    'Glass': ['glass', 'borosilicate', 'opalware', 'tempered', 'glassware'],
    'Steel': ['steel', 'stainless', 'iron', 'metal'],
    'Plastic': ['plastic', 'polymer', 'pvc', 'polyethylene', 'polypropylene'],
    'Polyhouse': ['polyhouse', 'greenhouse', 'film', 'shade net'],
    'Wooden': ['wood', 'wooden', 'timber', 'furniture'],
    'Textile': ['fabric', 'textile', 'cloth', 'cotton', 'polyester'],
    'Machinery': ['machine', 'equipment', 'motor', 'pump', 'engine'],
    'Chemical': ['chemical', 'acid', 'compound', 'solution']
}

# Sub-category mapping
SUB_CATEGORY_MAPPING = {
    'Glass': {
        'borosilicate': 'Borosilicate',
        'opalware': 'Opalware',
        'tempered': 'Tempered Glass',
        'plate': 'Plate',
        'bowl': 'Bowl',
        'cup': 'Cup'
    },
    'Wooden': {
        'spoon': 'Spoon',
        'fork': 'Fork',
        'plate': 'Plate',
        'bowl': 'Bowl',
        'furniture': 'Furniture'
    },
    'Steel': {
        'utensil': 'Utensil',
        'cutlery': 'Cutlery',
        'container': 'Container',
        'pipe': 'Pipe'
    }
}

# SQL query paths
SQL_SCHEMA = SQL_DIR / 'schema.sql'
SQL_AGGREGATIONS = SQL_DIR / 'aggregations.sql'
SQL_ANALYTICS = SQL_DIR / 'analytics.sql'

print(f"✅ Configuration loaded successfully")
print(f"📂 Project Root: {PROJECT_ROOT}")
print(f"📂 Database: {DATABASE_FILE}")
