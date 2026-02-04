# core/exceptions.py
"""
Custom exceptions for JARVIS.
Single Responsibility: Define all custom exceptions.
"""


class JarvisError(Exception):
    """Base exception for JARVIS errors."""
    pass


class CapabilityNotFoundError(JarvisError):
    """Raised when a requested capability doesn't exist."""
    pass


class MemoryError(JarvisError):
    """Raised when memory operations fail."""
    pass


class AIProviderError(JarvisError):
    """Raised when AI provider operations fail."""
    pass


class ConfigurationError(JarvisError):
    """Raised when configuration is invalid."""
    pass


class PermissionDeniedError(JarvisError):
    """Raised when an operation is not permitted."""
    pass