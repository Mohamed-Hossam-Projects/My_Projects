# capabilities/capability_registry.py
"""
Registry for managing JARVIS capabilities.
Single Responsibility: Manage capability registration and lookup.
"""

from typing import Dict, List, Optional, Type
from core.interfaces import Capability
from utils.logger import get_logger


class CapabilityRegistry:
    """
    Central registry for all JARVIS capabilities.
    Allows dynamic capability registration and discovery.
    """
    
    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}
        self._logger = get_logger("jarvis.capabilities.registry")
    
    def register(self, capability: Capability) -> None:
        """Register a capability."""
        if capability.name in self._capabilities:
            self._logger.warning(f"Overwriting capability: {capability.name}")
        
        self._capabilities[capability.name] = capability
        self._logger.info(f"Registered: {capability.name}")
    
    def unregister(self, name: str) -> bool:
        """Unregister a capability."""
        if name in self._capabilities:
            del self._capabilities[name]
            self._logger.info(f"Unregistered: {name}")
            return True
        return False
    
    def get(self, name: str) -> Optional[Capability]:
        """Get a capability by name."""
        return self._capabilities.get(name)
    
    def get_all(self) -> List[Capability]:
        """Get all registered capabilities."""
        return list(self._capabilities.values())
    
    def find_handler(self, command: str) -> Optional[Capability]:
        """Find a capability that can handle the command."""
        for capability in self._capabilities.values():
            if capability.can_handle(command):
                return capability
        return None
    
    def list_capabilities(self) -> List[Dict[str, str]]:
        """List all capabilities with their descriptions."""
        return [
            {
                "name": cap.name,
                "description": cap.description,
                "commands": cap.commands,
            }
            for cap in self._capabilities.values()
        ]