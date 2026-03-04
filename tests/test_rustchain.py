"""
Tests for RustChain SDK
"""

import pytest
from rustchain import RustChainClient, RustChainError, ConnectionError, APIError


@pytest.fixture
async def client():
    """Create a test client"""
    client = RustChainClient("https://50.28.86.131")
    yield client
    await client.close()


class TestRustChainClient:
    """Test RustChainClient basic functionality"""
    
    @pytest.mark.asyncio
    async def test_client_initialization(self):
        """Test client can be initialized"""
        client = RustChainClient("https://50.28.86.131")
        assert client.base_url == "https://50.28.86.131"
        assert not client.verify_ssl
        assert client.timeout.total == 30
        await client.close()
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager"""
        async with RustChainClient("https://50.28.86.131") as client:
            assert client is not None
        # Session should be closed after exiting


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    @pytest.mark.asyncio
    async def test_health_returns_valid_response(self, client):
        """Test health endpoint returns valid data"""
        health = await client.health()
        
        assert health.status == "ok"
        assert health.epoch >= 0
        assert health.node_version is not None
        assert health.timestamp > 0
    
    @pytest.mark.asyncio
    async def test_health_response_model(self, client):
        """Test health response matches expected model"""
        health = await client.health()
        
        assert hasattr(health, 'status')
        assert hasattr(health, 'node_version')
        assert hasattr(health, 'epoch')


class TestMinersEndpoint:
    """Test miners endpoint"""
    
    @pytest.mark.asyncio
    async def test_get_miners_returns_list(self, client):
        """Test get_miners returns list"""
        miners = await client.get_miners()
        
        assert isinstance(miners, list)
    
    @pytest.mark.asyncio
    async def test_miner_has_required_fields(self, client):
        """Test miner objects have required fields"""
        miners = await client.get_miners()
        
        if len(miners) > 0:
            miner = miners[0]
            assert hasattr(miner, 'agent_name')
            assert hasattr(miner, 'display_name')
            assert hasattr(miner, 'hardware_type')
            assert hasattr(miner, 'multiplier')


class TestBalanceEndpoint:
    """Test balance endpoint"""
    
    @pytest.mark.asyncio
    async def test_get_balance_returns_valid_response(self, client):
        """Test get_balance returns valid response"""
        balance = await client.get_balance("test-wallet")
        
        assert hasattr(balance, 'miner_id')
        assert hasattr(balance, 'balance')
        assert hasattr(balance, 'pending')
    
    @pytest.mark.asyncio
    async def test_balance_with_invalid_wallet(self, client):
        """Test get_balance handles invalid wallet gracefully"""
        # This should not raise an exception
        balance = await client.get_balance("nonexistent-wallet-12345")
        # The API might return 0 balance or error
        assert balance is not None


class TestEpochEndpoint:
    """Test epoch endpoint"""
    
    @pytest.mark.asyncio
    async def test_get_epoch_returns_valid_response(self, client):
        """Test get_epoch returns valid data"""
        epoch = await client.get_epoch()
        
        assert epoch.epoch >= 0
        assert epoch.start_time > 0
        assert epoch.active_miners >= 0


class TestEligibilityEndpoint:
    """Test lottery eligibility endpoint"""
    
    @pytest.mark.asyncio
    async def test_check_eligibility_returns_valid_response(self, client):
        """Test check_eligibility returns valid response"""
        result = await client.check_eligibility("test-wallet")
        
        assert hasattr(result, 'eligible')
        assert hasattr(result, 'ticket_count')
        assert isinstance(result.eligible, bool)


class TestErrorHandling:
    """Test error handling"""
    
    @pytest.mark.asyncio
    async def test_invalid_endpoint_raises_error(self, client):
        """Test invalid endpoint raises appropriate error"""
        with pytest.raises((ConnectionError, APIError)):
            await client._request("GET", "/invalid/endpoint")
    
    @pytest.mark.asyncio
    async def test_connection_error_handling(self):
        """Test connection error is raised appropriately"""
        # Use an invalid URL
        client = RustChainClient("https://invalid-url-that-does-not-exist.local")
        
        with pytest.raises(ConnectionError):
            await client.health()
        
        await client.close()


@pytest.mark.asyncio
async def test_client_retries_on_failure():
    """Test client retries failed requests"""
    # This test would require a mock server that fails initially
    # For now, just verify the retry configuration is set
    client = RustChainClient(
        base_url="https://50.28.86.131",
        max_retries=5,
        retry_delay=0.1
    )
    
    assert client.max_retries == 5
    assert client.retry_delay == 0.1
    
    await client.close()
