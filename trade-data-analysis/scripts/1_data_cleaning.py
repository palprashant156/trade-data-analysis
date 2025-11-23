import pandas as pd
from utils.config import RAW_DATA_FILE, CLEANED_DATA_FILE

def clean_data(input_file, output_file):
    """
    Reads raw data from an Excel file, cleans it, and saves it to a CSV file.
    """
    # Read the raw data
    df = pd.read_excel(input_file)

    # Clean the column names
    df.columns = [col.strip().lower().replace(' ', '_').replace('(', '').replace(')', '') for col in df.columns]

    # Save the cleaned data
    df.to_csv(output_file, index=False)
    print(f"Data cleaned and saved to {output_file}")

if __name__ == "__main__":
    clean_data(RAW_DATA_FILE, CLEANED_DATA_FILE)