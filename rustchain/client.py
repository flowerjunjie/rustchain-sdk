"""
RustChain SDK Client
Async Python client for RustChain blockchain API
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List
from urllib.parse import urljoin

import aiohttp
from pydantic import BaseModel, validate_arguments

# Configure logging
logger = logging.getLogger(__name__)


class RustChainError(Exception):
    """Base exception for RustChain SDK errors"""
    pass


class ConnectionError(RustChainError):
    """Connection or network error"""
    pass


class APIError(RustChainError):
    """API returned an error response"""
    pass


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    node_version: str
    epoch: int
    timestamp: int


class MinerInfo(BaseModel):
    """Information about a miner"""
    agent_name: str
    display_name: str
    hardware_type: str
    multiplier: float
    shares: int
    last_seen: int


class BalanceResponse(BaseModel):
    """Wallet balance response"""
    miner_id: str
    balance: float
    pending: float


class EpochInfo(BaseModel):
    """Current epoch information"""
    epoch: int
    start_time: int
    end_time: int
    active_miners: int


class EligibilityResponse(BaseModel):
    """Lottery eligibility check response"""
    eligible: bool
    reason: Optional[str]
    ticket_count: int


class TransferResponse(BaseModel):
    """Wallet transfer response"""
    success: bool
    tx_hash: Optional[str]
    message: str


@validate_arguments
class RustChainClient:
    """
    Async client for RustChain blockchain API
    
    Args:
        base_url: Base URL of the RustChain node (default: https://50.28.86.131)
        verify_ssl: Verify SSL certificates (default: False for self-signed certs)
        timeout: Request timeout in seconds (default: 30)
        max_retries: Maximum number of retries (default: 3)
        retry_delay: Initial retry delay in seconds (default: 1)
    
    Example:
        >>> client = RustChainClient("https://50.28.86.131")
        >>> health = await client.health()
        >>> print(health.status)
    """
    
    def __init__(
        self,
        base_url: str = "https://50.28.86.131",
        verify_ssl: bool = False,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.verify_ssl = verify_ssl
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(ssl=self.verify_ssl)
            self._session = aiohttp.ClientSession(
                connector=connector,
                timeout=self.timeout,
                trust_env=True,
            )
        return self._session
    
    async def close(self):
        """Close the client session"""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Make HTTP request with retry logic
        
        Args:
            method: HTTP method
            path: API path
            **kwargs: Additional arguments for aiohttp
        
        Returns:
            Response JSON data
        
        Raises:
            ConnectionError: Network/connection error
            APIError: API returned error status
        """
        url = urljoin(self.base_url, path)
        session = await self._get_session()
        
        for attempt in range(self.max_retries):
            try:
                async with session.request(method, url, **kwargs) as response:
                    if response.status >= 400:
                        error_text = await response.text()
                        raise APIError(
                            f"API error {response.status}: {error_text}"
                        )
                    return await response.json()
                    
            except aiohttp.ClientError as e:
                if attempt == self.max_retries - 1:
                    raise ConnectionError(f"Connection failed: {e}")
                
                # Exponential backoff
                delay = self.retry_delay * (2 ** attempt)
                logger.warning(f"Request failed, retrying in {delay}s...")
                await asyncio.sleep(delay)
    
    async def health(self) -> HealthResponse:
        """
        Check node health status
        
        Returns:
            HealthResponse with node status
        """
        data = await self._request("GET", "/health")
        return HealthResponse(**data)
    
    async def get_miners(self) -> List[MinerInfo]:
        """
        Get list of active miners
        
        Returns:
            List of miner information
        
        Example:
            >>> miners = await client.get_miners()
            >>> for miner in miners:
            ...     print(f"{miner.agent_name}: {miner.multiplier}x")
        """
        data = await self._request("GET", "/api/miners")
        return [MinerInfo(**m) for m in data]
    
    async def get_balance(self, miner_id: str) -> BalanceResponse:
        """
        Get wallet balance for a miner
        
        Args:
            miner_id: Miner wallet ID
        
        Returns:
            BalanceResponse with balance information
        
        Example:
            >>> balance = await client.get_balance("my-wallet")
            >>> print(f"Balance: {balance.balance} RTC")
        """
        params = {"miner_id": miner_id}
        data = await self._request("GET", "/wallet/balance", params=params)
        return BalanceResponse(**data)
    
    async def get_epoch(self) -> EpochInfo:
        """
        Get current epoch information
        
        Returns:
            EpochInfo with epoch details
        """
        data = await self._request("GET", "/epoch")
        return EpochInfo(**data)
    
    async def check_eligibility(self, miner_id: str) -> EligibilityResponse:
        """
        Check lottery eligibility for a miner
        
        Args:
            miner_id: Miner wallet ID
        
        Returns:
            EligibilityResponse with eligibility status
        
        Example:
            >>> result = await client.check_eligibility("my-wallet")
            >>> if result.eligible:
            ...     print("Eligible for lottery!")
        """
        params = {"miner_id": miner_id}
        data = await self._request("GET", "/lottery/eligibility", params=params)
        return EligibilityResponse(**data)
    
    async def submit_attestation(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Submit attestation payload
        
        Args:
            payload: Attestation payload (see RustChain docs)
        
        Returns:
            Submission response
        """
        data = await self._request("POST", "/attest/submit", json=payload)
        return data
    
    async def transfer(
        self,
        from_wallet: str,
        to_wallet: str,
        amount: float,
        private_key: str
    ) -> TransferResponse:
        """
        Transfer RTC between wallets
        
        Args:
            from_wallet: Source wallet address
            to_wallet: Destination wallet address
            amount: Amount to transfer
            private_key: Private key for signing
        
        Returns:
            TransferResponse with transfer result
        
        Example:
            >>> result = await client.transfer(
            ...     "wallet1", "wallet2", 10.0, private_key
            ... )
            >>> print(f"Transfer successful: {result.success}")
        """
        payload = {
            "from_wallet": from_wallet,
            "to_wallet": to_wallet,
            "amount": amount,
            "private_key": private_key,
        }
        data = await self._request("POST", "/wallet/transfer/signed", json=payload)
        return TransferResponse(**data)
    
    async def get_block(self, block_number: int) -> Dict[str, Any]:
        """
        Get block information by number
        
        Args:
            block_number: Block number
        
        Returns:
            Block data
        """
        data = await self._request("GET", f"/block/{block_number}")
        return data
    
    async def get_latest_blocks(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get latest blocks
        
        Args:
            limit: Number of blocks to return (default: 10)
        
        Returns:
            List of block data
        """
        params = {"limit": limit}
        data = await self._request("GET", "/blocks", params=params)
        return data
