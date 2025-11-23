import sqlite3
import pandas as pd
from utils.config import CLEANED_DATA_FILE, DATABASE_FILE, SQL_SCHEMA

def create_database_and_load_data(db_path, schema_file, csv_file):
    """
    Creates a SQLite database, a table, and loads data from a CSV file.
    """
    # Connect to the SQLite database (or create it if it doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Read the schema from the .sql file and execute it
    with open(schema_file, 'r') as f:
        schema = f.read()
    cursor.executescript(schema)

    # Load the cleaned data from the CSV file
    df = pd.read_csv(csv_file)

    # Write the data to the SQL table
    df.to_sql('trade_data', conn, if_exists='replace', index=False)

    conn.commit()
    conn.close()
    print(f"Database created and data loaded into 'trade_data' table.")

def analyze_data(db_path):
    """
    Connects to the database and performs a simple analysis.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Example analysis: Get the total trade value per year
    cursor.execute("""
        SELECT year, SUM(value_usd) as total_trade_value
        FROM trade_data
        GROUP BY year
        ORDER BY year;
    """)

    results = cursor.fetchall()
    print("\nTotal trade value per year:")
    for row in results:
        print(row)

    conn.close()

if __name__ == "__main__":
    create_database_and_load_data(DATABASE_FILE, SQL_SCHEMA, CLEANED_DATA_FILE)
    analyze_data(DATABASE_FILE)