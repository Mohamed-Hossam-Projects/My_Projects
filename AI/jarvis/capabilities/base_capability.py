# capabilities/base_capability.py
"""
Base capability class for JARVIS plugins.
Open/Closed: New capabilities can be added without modifying existing code.
"""

from abc import ABC, abstractmethod
from typing import List, Any, Optional
from core.interfaces import Capability
from utils.logger import get_logger


class BaseCapability(Capability, ABC):
    """
    Base class for all JARVIS capabilities.
    Provides common functionality for capability implementations.
    """
    
    def __init__(self):
        self._logger = get_logger(f"jarvis.capability.{self.name}")
        self._enabled = True
    
    @property
    def enabled(self) -> bool:
        return self._enabled
    
    def enable(self) -> None:
        """Enable this capability."""
        self._enabled = True
        self._logger.info(f"Capability {self.name} enabled")
    
    def disable(self) -> None:
        """Disable this capability."""
        self._enabled = False
        self._logger.info(f"Capability {self.name} disabled")
    
    def can_handle(self, command: str) -> bool:
        """Check if this capability can handle the command."""
        if not self._enabled:
            return False
        
        command_lower = command.lower()
        return any(
            cmd.lower() in command_lower 
            for cmd in self.commands
        )
    
    async def execute(self, command: str, **kwargs) -> Any:
        """Execute with error handling."""
        if not self._enabled:
            return f"Capability {self.name} is disabled"
        
        try:
            return await self._execute_impl(command, **kwargs)
        except Exception as e:
            self._logger.error(f"Execution failed: {e}")
            return f"Error executing {self.name}: {e}"
    
    @abstractmethod
    async def _execute_impl(self, command: str, **kwargs) -> Any:
        """Implementation of capability execution."""
        pass