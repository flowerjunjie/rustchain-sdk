# RustChain Python SDK

> Async Python SDK for RustChain Blockchain - Proof-of-Antiquity consensus

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

RustChain is a Proof-of-Antiquity blockchain that rewards real vintage hardware (PowerPC G4/G5, 68K Macs, SPARC) with higher mining multipliers. This SDK makes it easy to interact with the RustChain network programmatically.

## Features

- 🚀 **Async/Await** - Fully async with aiohttp
- 📊 **Complete API Coverage** - All RustChain node endpoints
- 🔒 **Type Hints** - Full type annotations with Pydantic
- 🔄 **Retry Logic** - Automatic retry with exponential backoff
- 🔧 **SSL Configurable** - Handles self-signed certificates
- 🧪 **Well-Tested** - Pytest test suite included

## Installation

### From GitHub

```bash
pip install git+https://github.com/flowerjunjie/rustchain-sdk.git
```

### From PyPI (coming soon)

```bash
pip install rustchain-sdk
```

## Quick Start

```python
import asyncio
from rustchain import RustChainClient

async def main():
    # Create client
    client = RustChainClient("https://50.28.86.131")
    
    # Check node health
    health = await client.health()
    print(f"Node Status: {health.status}")
    print(f"Epoch: {health.epoch}")
    
    # Get active miners
    miners = await client.get_miners()
    print(f"Active Miners: {len(miners)}")
    
    for miner in miners:
        print(f"  - {miner.agent_name}: {miner.multiplier}x multiplier")
    
    # Get wallet balance
    balance = await client.get_balance("my-wallet")
    print(f"Balance: {balance.balance} RTC")
    
    # Check lottery eligibility
    eligibility = await client.check_eligibility("my-wallet")
    print(f"Lottery Eligible: {eligibility.eligible}")
    
    await client.close()

asyncio.run(main())
```

## API Reference

### Health Check

```python
health = await client.health()
```

Returns node status, version, and current epoch.

### Get Miners

```python
miners = await client.get_miners()
```

Returns list of active miners with hardware info and multipliers.

### Get Balance

```python
balance = await client.get_balance("my-wallet-id")
```

Returns wallet balance and pending RTC.

### Get Epoch Info

```python
epoch = await client.get_epoch()
```

Returns current epoch information.

### Check Lottery Eligibility

```python
result = await client.check_eligibility("my-wallet-id")
```

Check if a miner is eligible for the lottery.

### Submit Attestation

```python
payload = {...}  # See RustChain docs
result = await client.submit_attestation(payload)
```

Submit hardware attestation.

### Transfer RTC

```python
result = await client.transfer(
    from_wallet="wallet1",
    to_wallet="wallet2",
    amount=10.0,
    private_key="your_private_key"
)
```

Transfer RTC between wallets.

### Block Information

```python
block = await client.get_block(12345)
blocks = await client.get_latest_blocks(limit=10)
```

Query block information.

## Advanced Usage

### Custom Timeout

```python
client = RustChainClient(
    base_url="https://50.28.86.131",
    timeout=60  # 60 second timeout
)
```

### Disable SSL Verification

```python
client = RustChainClient(
    base_url="https://50.28.86.131",
    verify_ssl=False  # For self-signed certs
)
```

### Custom Retry Logic

```python
client = RustChainClient(
    base_url="https://50.28.86.131",
    max_retries=5,
    retry_delay=2.0
)
```

## Error Handling

```python
from rustchain import RustChainClient, RustChainError, ConnectionError, APIError

try:
    balance = await client.get_balance("my-wallet")
except ConnectionError as e:
    print(f"Network error: {e}")
except APIError as e:
    print(f"API error: {e}")
except RustChainError as e:
    print(f"General error: {e}")
```

## Development

### Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=rustchain --cov-report=html
```

### Code Style

```bash
# Format code
black rustchain/

# Type checking
mypy rustchain/
```

## About RustChain

RustChain uses **Proof-of-Antiquity** consensus - instead of rewarding the fastest hardware, it rewards the **oldest hardware**!

- **PowerPC G4 (1999)**: 2.5x mining multiplier
- **PowerPC G5 (2003)**: 2.0x mining multiplier
- **Pentium 4 (2000)**: 1.5x mining multiplier

Every miner must prove their hardware is real through 6 hardware fingerprinting checks:

1. Clock-Skew & Oscillator Drift
2. Cache Timing Fingerprint
3. SIMD Unit Identity
4. Thermal Drift Entropy
5. Instruction Path Jitter
6. Anti-Emulation Checks

## Links

- **GitHub**: https://github.com/Scottcjn/Rustchain
- **Documentation**: https://rustchain.org
- **Explorer**: https://50.28.86.131/explorer
- **Discord**: https://discord.gg/VqVVS2CW9Q
- **RustChain Bounties**: https://github.com/Scottcjn/rustchain-bounties

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

**Built with ❤️ for the RustChain ecosystem**
