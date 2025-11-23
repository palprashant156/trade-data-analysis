import pandas as pd
from utils.config import CLEANED_DATA_FILE

def feature_engineering(input_file, output_file):
    """
    Loads cleaned data, creates new features, and saves the updated data.
    """
    # Load the cleaned data
    df = pd.read_csv(input_file)

    # Create a 'year_partner' feature
    df['year_partner'] = df['year'].astype(str) + '_' + df['partner_country']

    # Save the data with new features
    df.to_csv(output_file, index=False)
    print(f"Feature engineering complete. Data saved to {output_file}")

if __name__ == "__main__":
    feature_engineering(CLEANED_DATA_FILE, CLEANED_DATA_FILE)