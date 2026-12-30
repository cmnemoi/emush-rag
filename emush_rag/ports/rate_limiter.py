from abc import abstractmethod

from emush_rag.services import Service


class RateLimiter(Service):
    """Port for rate limiting functionality"""

    @abstractmethod
    def is_allowed(self, client_id: str) -> bool:
        """Check if a request from the given client is allowed"""

    @abstractmethod
    def record_request(self, client_id: str) -> None:
        """Record a request from the given client"""
