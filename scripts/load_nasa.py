import os
import time
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv

# Initialize Supabase client
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

def escape_quotes(value):
    return value.replace("'", "''") if isinstance(value, str) else value

def load_nasa_apod_to_supabase():
    # CSV Path
    csv_path = "../data/staged/nasa_apod_cleaned.csv"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Missing file: {csv_path}")

    df = pd.read_csv(csv_path)

    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df["inserted_at"] = pd.Timestamp.now().strftime("%Y-%m-%dT%H:%M:%S")

    batch_size = 10

    for i in range(0, len(df), batch_size):
        batch_df = df.iloc[i:i + batch_size]
        batch = batch_df.where(pd.notnull(batch_df), None).to_dict("records")

        values = [
            (
                f"('{r['date']}', "
                f"'{escape_quotes(r['title'])}', "
                f"'{escape_quotes(r['explanation'])}', "
                f"'{escape_quotes(r.get('media_type', ''))}', "
                f"'{escape_quotes(r.get('url', ''))}')"
            )
            for r in batch
        ]

        insert_sql = (
            "INSERT INTO nasa_apod "
            "(date, title, explanation, media_type, image_url) "
            f"VALUES {','.join(values)};"
        )

        supabase.rpc("execute_sql", {"query": insert_sql}).execute()

        print(f"Inserted rows {i + 1} → {min(i + batch_size, len(df))}")
        time.sleep(0.4)

    print("🌌 Finished loading NASA APOD data!")

if __name__ == "__main__":
    load_nasa_apod_to_supabase()
