import pandas as pd
import os

def create_sample_data():
    """
    Creates a sample Excel file with trade data.
    """
    data = {
        'COUNTRY': ['USA', 'China', 'Germany', 'Japan', 'USA', 'China', 'Germany', 'Japan', 'USA', 'China'],
        'YEAR': [2020, 2020, 2020, 2020, 2021, 2021, 2021, 2021, 2022, 2022],
        'PRODUCT CATEGORY': ['Electronics', 'Textiles', 'Automotive', 'Electronics', 'Textiles', 'Automotive', 'Electronics', 'Textiles', 'Automotive', 'Electronics'],
        'TRADE FLOW': ['Import', 'Export', 'Import', 'Export', 'Import', 'Export', 'Import', 'Export', 'Import', 'Export'],
        'VALUE (USD)': [1000, 2000, 1500, 2500, 1200, 2200, 1600, 2600, 1300, 2800],
        'PARTNER COUNTRY': ['Mexico', 'USA', 'France', 'China', 'Canada', 'Germany', 'Japan', 'USA', 'Mexico', 'Canada']
    }

    df = pd.DataFrame(data)

    # Define the path to the raw data file
    raw_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw', 'Sample_Data_2.xlsx')

    # Create the directory if it doesn't exist
    os.makedirs(os.path.dirname(raw_data_path), exist_ok=True)

    # Save the DataFrame to an Excel file
    df.to_excel(raw_data_path, index=False)
    print(f"Sample data created at {raw_data_path}")

if __name__ == "__main__":
    create_sample_data()
