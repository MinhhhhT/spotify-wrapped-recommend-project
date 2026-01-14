import pandas as pd  
from google.cloud import bigquery 
import pandas_gbq
import requests 
import time 
import random

# --- CONFIG ---
SPOTIFY_TOKEN = 'BQAOn7Rv4jp8TQjBvDXLJ5YyPXQsuJ39Vqy2J9H9RmttEkVZbHEpZ_fH4YU2JAxPTCQcYugXJGWE-WNBAd3qWKlj0Sbm4LwJ5mv_XHcqWIiIX3qmFJskJ8Xijr2NYwTOHrcv1B_ScHO6edsDtIsgSKXZWrqXl7giS9PVoFOB_lpFnKJoucDc-RCahhf_AFpORaNlC99hczG5kuOXcGZrNci7aE5YYmPh8HK9BmialyXFqO3ODMHAmbr7Z6UbEY9_TscJZYxnADfXVdsc_tj7VpD8dSxZ5ZSllHzOAfHAh7_G131sAh9VILS0dGRB-eaVZT_d';
PROJECT_ID = "spotify-analysis-482506"
DATASET_ID = "staging"
TABLE_ID = "stg_track"

client = bigquery.Client(project=PROJECT_ID)

def get_bigquery_data(project_id, dataset_id, table_id): 
    query = f"""
        SELECT 
            track_name 
        FROM 
            `{project_id}.{dataset_id}.{table_id}`
        WHERE track_uri IS NULL OR track_uri = ''
        LIMIT 10
    """

    query_job = client.query(query)
    rows = list(query_job.result())
    if rows: 
        print(f"Found {len(rows)} rows that need enrichment")
        return rows
    else: 
        print("There are no data that need enrichment!")

def smart_sleep(current_index, total_rows, mode="short"): 
    if mode == "short":
        wait = random.uniform(1.5, 3.5)
        print(f"Waiting for {wait:.2f}s to avoid banned")
        time.sleep(wait)
    
    elif mode == "deep":
        if current_index + 1 != total_rows:
            wait = random.randint(1, 5)
            remaining = total_rows - (current_index + 1)
            print(f"Completely collect {current_index + 1} songs data, {remaining} songs remaining")
            print(f"Deep waiting in {wait}s to avoid banned")
            time.sleep(wait)
        else: 
            print("Done!")

def get_spotify_data(track_rows, project_id, dataset_id): 
    print("Getting data.......")
    enriched_results = []

    for index, row in enumerate(track_rows):
        track_name = row.track_name
        url = "https://api.spotify.com/v1/search"
        headers = {"Authorization": f"Bearer {SPOTIFY_TOKEN}"}
        params = {
            "q": f"track: {track_name}",
            "type": "track",
            "limit": 1
        }

        try: 
            res = requests.get(url, headers=headers, params=params, timeout=10)
            if res.status_code == 200: 
                items = res.json().get('tracks', {}).get('items', [])
                if items:
                    item = items[0]
                    result = {
                        "search_key": track_name, 
                        "track_uri": item['uri'],
                        "track_name": item['name'],
                        "album": item.get('album', {}).get('name'),
                        "album_uri": item.get('album', {}).get('uri'),
                        "artist": ", ".join([artist.get('name') for artist in item.get('artists', [])]),
                        "artist_uri": ", ".join([artist.get('uri') for artist in item.get('artists', [])])
                    }
                    enriched_results.append(result)
                    print(f"OK: {track_name} -> {result}")
                else: 
                    print(f"Can not find this song {track_name} on Spotify!")

            elif res.status_code == 429: 
                retry_after = int(res.headers.get("Retry-After", 10))

                # If waiting time greater than 60s, exit loop and return the current result
                if retry_after > 60: 
                    print(f"Stop taking more data after {retry_after}s")
                    break

                print(f"Rate Limit. Waiting {retry_after}s......")
            elif res.status_code == 401:
                print("Bad or expired token. This can happen if the user revoked a token or the access token has expired. You should re-authenticate the user.")
                break
            elif res.status_code == 403: 
                print("Bad OAuth request (wrong consumer key, bad nonce, expired timestamp...). Unfortunately, re-authenticating the user won't help here.")
                break
        except Exception as e: 
            print(f"Error when finding {track_name} data!")
            continue
        
        # Checking for the number of songs collected to execute the smart sleep function to avoid being banned
        current_count = index + 1
        if current_count % 5 == 0:
            create_temp_table(enriched_results, project_id, dataset_id)
            smart_sleep(index, len(track_rows), mode="deep")
        else: 
            smart_sleep(index, len(track_rows), mode="short")

    return enriched_results

def create_temp_table(enriched_results, project_id, dataset_id): 
    if enriched_results: 
        print("Creating a temp table stores enriched data on BigQuery......")
        df = pd.DataFrame(enriched_results)
        temp_table = f"{project_id}.{dataset_id}.temp_spotify_enrichment"

        pandas_gbq.to_gbq(df, temp_table, project_id=project_id, if_exists='replace')        
        print("Created temp table successfully")
    else: 
        print("There are no new data to create temp table!")

def main(): 
    rows = get_bigquery_data(PROJECT_ID, DATASET_ID, TABLE_ID)
    if not rows: 
        return 
    
    get_spotify_data(rows, PROJECT_ID, DATASET_ID)
    # enriched_results = get_spotify_data(rows, PROJECT_ID, DATASET_ID)

    # if enriched_results: 
    #     create_temp_table(enriched_results, PROJECT_ID, DATASET_ID)

if __name__ == "__main__":
    main()
