# memory/memory_manager.py
"""
High-level memory management.
Single Responsibility: Provide semantic memory operations.
"""

from typing import Any, Optional, List, Dict
from core.interfaces import StorageBackend, MemoryItem
from utils.logger import get_logger


class MemoryManager:
    """
    Manages different types of memories with semantic organization.
    Provides high-level memory operations.
    """
    
    # Memory categories
    USER_PREFERENCES = "user_preferences"
    USER_SKILLS = "user_skills"
    PROJECTS = "projects"
    CORRECTIONS = "corrections"
    WORKFLOWS = "workflows"
    GENERAL = "general"
    
    def __init__(self, storage: StorageBackend):
        self._storage = storage
        self._logger = get_logger("jarvis.memory")
    
    async def remember_preference(self, key: str, value: Any) -> None:
        """Store a user preference."""
        await self._storage.save(key, value, self.USER_PREFERENCES)
        self._logger.info(f"Remembered preference: {key}")
    
    async def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference."""
        result = await self._storage.load(key, self.USER_PREFERENCES)
        return result if result is not None else default
    
    async def remember_skill(self, skill_name: str, skill_data: Dict) -> None:
        """Store information about a user's skill."""
        await self._storage.save(skill_name, skill_data, self.USER_SKILLS)
    
    async def get_skills(self) -> List[str]:
        """Get all known user skills."""
        return await self._storage.list_keys(self.USER_SKILLS)
    
    async def remember_correction(self, original: str, corrected: str, context: str) -> None:
        """Store a correction for learning."""
        import time
        correction = {
            "original": original,
            "corrected": corrected,
            "context": context,
            "timestamp": time.time()
        }
        key = f"correction_{int(time.time() * 1000)}"
        await self._storage.save(key, correction, self.CORRECTIONS)
    
    async def search_memories(self, query: str) -> List[MemoryItem]:
        """Search across all memories."""
        return await self._storage.search(query)
    
    async def export_memories(self) -> Dict[str, Any]:
        """Export all memories for backup."""
        memories = {}
        categories = [
            self.USER_PREFERENCES,
            self.USER_SKILLS,
            self.PROJECTS,
            self.CORRECTIONS,
            self.WORKFLOWS,
            self.GENERAL,
        ]
        
        for category in categories:
            keys = await self._storage.list_keys(category)
            memories[category] = {}
            for key in keys:
                value = await self._storage.load(key, category)
                memories[category][key] = value
        
        return memories