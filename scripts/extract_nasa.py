import json
from pathlib import Path
from datetime import datetime
import requests
from dotenv import load_dotenv
import os

# Base data folders
BASE_DIR = Path(__file__).resolve().parents[1] / "data"
RAW_DIR = BASE_DIR / "raw"
IMG_DIR = BASE_DIR / "images"

# Create directories
RAW_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)

def extract_nasa_apod(date=None):
    """Fetch NASA APOD data + download image."""

    # Load API key
    load_dotenv()
    api_key = os.getenv("NASA_API_KEY")

    if not api_key:
        raise ValueError("NASA_API_KEY not found in .env file")

    url = "https://api.nasa.gov/planetary/apod"
    params = {"api_key": api_key}
    if date:
        params["date"] = date  # Optional: YYYY-MM-DD

    # Request APOD data
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()

    # Save metadata as JSON
    json_file = RAW_DIR / f"nasa_apod_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    json_file.write_text(json.dumps(data, indent=2))
    print(f"Extracted NASA APOD metadata saved to: {json_file}")

    # Download image (if media type is image)
    if data.get("media_type") == "image" and "url" in data:
        img_url = data["url"]
        img_ext = img_url.split(".")[-1]  # jpg, png, etc.
        img_name = f"apod_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{img_ext}"
        img_path = IMG_DIR / img_name

        img_data = requests.get(img_url).content
        img_path.write_bytes(img_data)
        print(f"Image downloaded to: {img_path}")
    else:
        print("No downloadable image today (media type is not 'image').")

    return data


# Run function
if __name__ == "__main__":
    extract_nasa_apod()
