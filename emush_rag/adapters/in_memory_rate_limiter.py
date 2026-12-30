from collections import defaultdict
from datetime import datetime, timedelta

from emush_rag.ports.clock import Clock
from emush_rag.ports.rate_limiter import RateLimiter
from emush_rag.services import needs


class InMemoryRateLimiter(RateLimiter):
    """In-memory implementation of rate limiting"""

    clock = needs(Clock)

    def __init__(self, max_requests: int = 5, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[datetime]] = defaultdict(list)

    def _clean_old_requests(self, client_id: str) -> None:
        """Clean up old requests outside the current window"""
        now = self.clock.now()
        window_start = now - timedelta(seconds=self.window_seconds)
        self.requests[client_id] = [ts for ts in self.requests[client_id] if ts > window_start]

    def is_allowed(self, client_id: str) -> bool:
        """Check if a request from the given client is allowed"""
        self._clean_old_requests(client_id)
        return len(self.requests[client_id]) < self.max_requests

    def record_request(self, client_id: str) -> None:
        """Record a request from the given client"""
        self._clean_old_requests(client_id)
        self.requests[client_id].append(self.clock.now())
