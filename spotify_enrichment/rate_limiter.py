import time 
import random 

class RateLimiter:    
    def __init__(
            self, 
            short_min=1.5, 
            short_max=3.5,
            deep_min=10,
            deep_max=30,
            batch_size=10,
            logger=None
    ): 
        self.short_min = short_min
        self.short_max = short_max
        self.deep_min = deep_min 
        self.deep_max = deep_max
        self.batch_size = batch_size
        self.logger = logger

    def short_sleep(self): 
        wait = random.uniform(self.short_min, self.short_max)
        if self.logger: 
            self.logger.info(f"Short sleep {wait:.2f}s to avoid rate limit")
        time.sleep(wait)

    def deep_sleep(self): 
        wait = random.randint(self.deep_min, self.deep_max)
        if self.logger: 
            self.logger.warning(f"Deep sleep {wait}s after batch to avoid IP ban")
        time.sleep(wait)

    def apply(self, current_index): 
        if (current_index + 1) % self.batch_size == 0: 
            self.deep_sleep()
        else: 
            self.short_sleep()