# Business Logic    

from datetime import datetime
from spotify_exceptions import SpotifyRateLimit, SpotifyRateLimitTooLong

class EnrichmentService: 
    def __init__(self, spotify_client, loader, rate_limiter, logger, flush_size=5): 
        self.spotify = spotify_client
        self.rate_limiter = rate_limiter
        self.loader = loader
        self.logger = logger
        self.flush_size = flush_size

        self.buffer = []
    
    def flush(self):
        if self.buffer: 
            self.logger.info(f"Flushing {len(self.buffer)} records to BigQuery")
            self.loader.append(self.buffer)
            self.buffer.clear()

    def enrich_tracks(self, tracks): 
        for index, row in enumerate(tracks): 
            track_name = row.track_name
            search_key = row.search_key
            self.logger.info(f"Enriching: {track_name}")

            try:
                item = self.spotify.search_track(search_key)

                if not item: 
                    self.logger.warning(f"Not found: {track_name}")
                else: 
                    self.buffer.append({
                        "search_key": search_key, 
                        "track_uri": item["uri"],
                        "track_name": item["name"],
                        "album_uri": item["album"]["uri"],
                        "album_name": item["album"]["name"],
                        "artist_uri": ", ".join(a["uri"] for a in item["artists"]),
                        "artist_name": ", ".join(a["name"] for a in item["artists"]),
                        "load_time": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    })

            except SpotifyRateLimitTooLong as e: 
                self.logger.error(str(e))
                self.logger.warning("Rate limit too long. Flushing buffer and stopping job")
                self.flush()
                raise 

            except Exception as e: 
                self.logger.error(f"Failed {track_name}: {str(e)}")
                self.logger.waring("Flushing current buffer before exit")
                self.flush()
                raise   # stop job

            # Flush by batch    
            if len(self.buffer) >= self.flush_size: 
                self.flush()

            # Rate limit control
            self.rate_limiter.apply(index)

        # Flush remaining data at the end of the job
        self.flush()