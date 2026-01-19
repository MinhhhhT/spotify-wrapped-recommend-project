# API Layer

import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from spotify_exceptions import SpotifyRateLimitTooLong, SpotifyRateLimit

class SpotifyClient: 
    BASE_URL = "https://api.spotify.com/v1/search"

    def __init__(self, token, timeout=10, max_retry_after=120):
        self.headers = {"Authorization": f"Bearer {token}"}
        self.timeout = timeout
        self.max_retry_after = max_retry_after

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2), 
        retry=retry_if_exception_type(requests.exceptions.RequestException)
    )
    def search_track(self, search_key):
        params = {
            "q": f"{search_key}",
            "type": "track",
            "limit": 1
        }

        res = requests.get(
            self.BASE_URL, 
            headers = self.headers,
            params = params, 
            timeout = self.timeout
        )

        if res.status_code == 401: 
            raise Exception("Spotify token expired")
        
        if res.status_code == 429: 
            retry_after = int(res.headers.get("Retry-After", "10"))

            # If waiting time is too long --> Stop job
            if retry_after > self.max_retry_after: 
                raise SpotifyRateLimitTooLong(retry_after)
        
            raise SpotifyRateLimit(retry_after)
        
        res.raise_for_status()

        items = res.json().get("tracks", {}).get("items", [])
        return items[0] if items else None