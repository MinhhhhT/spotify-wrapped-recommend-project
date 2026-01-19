import os 
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
DATASET_ID = os.getenv("DATASET_ID")
SOURCE_TABLE_ID = os.getenv("SOURCE_TABLE_ID")
TEMP_TABLE = os.getenv("TEMP_TABLE", "temp_spotify_enrichment")

SPOTIFY_TOKEN = os.getenv("SPOTIFY_TOKEN")

BATCH_SIZE = int(os.getenv("BATCH_SIZE", "200"))
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "10"))

if not SPOTIFY_TOKEN: 
    raise ValueError("Missing SPOTIFY_TOKEN environment variable")