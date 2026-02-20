import pandas as pd
import os

RAW_FOLDER = "data/raw/"
CLEAN_FOLDER = "data/clean/"

# Create clean folder if not exists
os.makedirs(CLEAN_FOLDER, exist_ok=True)

# List all CSV files in raw folder
files = [f for f in os.listdir(RAW_FOLDER) if f.endswith(".csv")]

for file in files:
    print(f"Cleaning file: {file}")

    # Read raw file
    df = pd.read_csv(RAW_FOLDER + file)

    # Convert Date column to datetime
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

    # Drop rows where date is invalid or missing
    df = df.dropna(subset=['Date'])

    # Remove duplicates
    df = df.drop_duplicates()

    # Sort by Date
    df = df.sort_values(by='Date')

    # Save cleaned file
    cleaned_file_path = CLEAN_FOLDER + "cleaned_" + file
    df.to_csv(cleaned_file_path, index=False)

    print(f"Saved cleaned file: {cleaned_file_path}")

print("\nCleaning Completed Successfully! ✨")