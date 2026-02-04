# core/interfaces.py
"""
Abstract interfaces for JARVIS components.
Dependency Inversion: High-level modules depend on abstractions.
Interface Segregation: Specific interfaces for each concern.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class Message:
    """Represents a conversation message."""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: Optional[float] = None


@dataclass
class MemoryItem:
    """Represents a stored memory item."""
    key: str
    value: Any
    category: str
    created_at: float
    updated_at: float
    version: int = 1


class AIProvider(ABC):
    """Interface for AI/LLM providers."""
    
    @abstractmethod
    async def generate_response(
        self,
        messages: List[Message],
        system_prompt: str,
        **kwargs
    ) -> str:
        """Generate a response from the AI model."""
        pass
    
    @abstractmethod
    async def generate_code(
        self,
        prompt: str,
        language: str = "python"
    ) -> str:
        """Generate code based on prompt."""
        pass


class StorageBackend(ABC):
    """Interface for persistent storage."""
    
    @abstractmethod
    async def save(self, key: str, value: Any, category: str = "general") -> None:
        """Save a value to storage."""
        pass
    
    @abstractmethod
    async def load(self, key: str, category: str = "general") -> Optional[Any]:
        """Load a value from storage."""
        pass
    
    @abstractmethod
    async def delete(self, key: str, category: str = "general") -> bool:
        """Delete a value from storage."""
        pass
    
    @abstractmethod
    async def list_keys(self, category: str = "general") -> List[str]:
        """List all keys in a category."""
        pass
    
    @abstractmethod
    async def search(self, query: str, category: Optional[str] = None) -> List[MemoryItem]:
        """Search for items matching query."""
        pass


class SpeechProvider(ABC):
    """Interface for speech services."""
    
    @abstractmethod
    def speak(self, text: str) -> None:
        """Convert text to speech."""
        pass
    
    @abstractmethod
    def listen(self, timeout: Optional[float] = None) -> Optional[str]:
        """Listen for speech and convert to text."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if speech services are available."""
        pass


class Capability(ABC):
    """Interface for JARVIS capabilities/plugins."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique name for this capability."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Description of what this capability does."""
        pass
    
    @property
    @abstractmethod
    def commands(self) -> List[str]:
        """List of commands this capability handles."""
        pass
    
    @abstractmethod
    async def execute(self, command: str, **kwargs) -> Any:
        """Execute the capability."""
        pass
    
    @abstractmethod
    def can_handle(self, command: str) -> bool:
        """Check if this capability can handle the command."""
        pass