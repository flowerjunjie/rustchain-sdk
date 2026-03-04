"""
RustChain Python SDK
Proof-of-Antiquity Blockchain Client Library

Example:
    >>> from rustchain import RustChainClient
    >>> client = RustChainClient("https://50.28.86.131")
    >>> health = await client.health()
    >>> miners = await client.get_miners()
    >>> balance = await client.get_balance("my-wallet")
"""

from .client import RustChainClient
from .exceptions import RustChainError, ConnectionError, APIError

__version__ = "0.1.0"
__all__ = ["RustChainClient", "RustChainError", "ConnectionError", "APIError"]
