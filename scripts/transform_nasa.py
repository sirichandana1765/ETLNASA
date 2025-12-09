import pandas as pd
import json
import glob
import os

def transform_nasa_apod():
    # Create staged data folder
    os.makedirs("../data/staged", exist_ok=True)

    # Get the latest raw NASA JSON file
    latest_file = sorted(glob.glob("../data/raw/nasa_apod_*.json"))[-1]

    with open(latest_file, "r") as f:
        data = json.load(f)

    # Convert JSON to DataFrame (single row)
    df = pd.DataFrame([{
        "title": data.get("title"),
        "date": data.get("date"),
        "explanation": data.get("explanation"),
        "media_type": data.get("media_type"),
        "url": data.get("url"),
        "hdurl": data.get("hdurl", None),
        "extracted_at": pd.Timestamp.now()
    }])

    # Save cleaned file
    output_path = "../data/staged/nasa_apod_cleaned.csv"
    df.to_csv(output_path, index=False)

    print(f"Transformed NASA APOD record saved to: {output_path}")
    return df


if __name__ == "__main__":
    transform_nasa_apod()
