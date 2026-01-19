# Orchestration Layer

from config import * 
from logger import setup_logger 
from spotify_client import SpotifyClient 
from bigquery_repository import BigQueryRepository
from enrichment_service import EnrichmentService
from loader import BigQueryLoader
from rate_limiter import RateLimiter

def main(): 
    logger = setup_logger()
    logger.info("Starting Spotify enrichment job")

    spotify = SpotifyClient(token=SPOTIFY_TOKEN, timeout=API_TIMEOUT, max_retry_after=60)
    rate_limiter = RateLimiter(
        short_min = 2, 
        short_max = 5,
        deep_min = 60,
        deep_max = 180,
        batch_size = 50,
        logger = logger
    )

    bq_repo = BigQueryRepository(PROJECT_ID)
    loader = BigQueryLoader(PROJECT_ID, DATASET_ID, TEMP_TABLE)
    service = EnrichmentService(
        spotify_client = spotify,
        rate_limiter = rate_limiter,
        loader=loader, 
        logger=logger, 
        flush_size=50
    )

    tracks = bq_repo.get_tracks_need_enrichment(DATASET_ID, SOURCE_TABLE_ID, BATCH_SIZE)

    if not tracks: 
        logger.info("No tracks need enrichment")
        return 
    
    try: 
        logger.info(f"Finding data for {len(tracks)} songs")
        service.enrich_tracks(tracks)
        logger.info("Enrichment job completed successfully")
    except Exception as e: 
        logger.error(f"Job stopped due to critical error: {str(e)}")
        logger.warning(f"Partial data has been saved to BigQuery")

if __name__ == "__main__":
    main()