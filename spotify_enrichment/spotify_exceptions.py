# spotify_exceptions.py

class SpotifyRateLimitTooLong(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after
        super().__init__(f"Spotify rate limit too long: retry after {retry_after}s")

class SpotifyRateLimit(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after
        super().__init__(f"Spotify rate limited. Retry after {retry_after}s")