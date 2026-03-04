"""
Custom exceptions for RustChain SDK
"""


class RustChainError(Exception):
    """Base exception for RustChain SDK errors"""
    pass


class ConnectionError(RustChainError):
    """Connection or network error"""
    pass


class APIError(RustChainError):
    """API returned an error response"""
    pass


class ValidationError(RustChainError):
    """Input validation error"""
    pass


class WalletError(RustChainError):
    """Wallet operation error"""
    pass
