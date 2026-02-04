# memory/storage/json_storage.py
"""
JSON file-based storage backend.
Single Responsibility: Handle JSON file persistence.
"""

import json
import asyncio
from pathlib import Path
from typing import Any, Optional, List, Dict
from dataclasses import asdict

from memory.storage.base_storage import BaseStorage
from core.interfaces import MemoryItem
from config.settings import get_settings
from utils.logger import get_logger


class JsonStorage(BaseStorage):
    """JSON file-based storage implementation."""
    
    def __init__(self, base_path: Optional[Path] = None):
        self._base_path = base_path or get_settings().memory_dir
        self._base_path.mkdir(parents=True, exist_ok=True)
        self._logger = get_logger("jarvis.storage.json")
        self._cache: Dict[str, Dict[str, MemoryItem]] = {}
        self._lock = asyncio.Lock()
    
    def _get_category_path(self, category: str) -> Path:
        """Get the file path for a category."""
        return self._base_path / f"{category}.json"
    
    async def _load_category(self, category: str) -> Dict[str, MemoryItem]:
        """Load all items in a category."""
        if category in self._cache:
            return self._cache[category]
        
        path = self._get_category_path(category)
        if not path.exists():
            self._cache[category] = {}
            return {}
        
        try:
            async with self._lock:
                data = await asyncio.to_thread(path.read_text)
                raw_items = json.loads(data)
                items = {
                    key: MemoryItem(**item) 
                    for key, item in raw_items.items()
                }
                self._cache[category] = items
                return items
        except Exception as e:
            self._logger.error(f"Failed to load category {category}: {e}")
            return {}
    
    async def _save_category(self, category: str) -> None:
        """Save all items in a category to file."""
        if category not in self._cache:
            return
        
        path = self._get_category_path(category)
        data = {
            key: asdict(item) 
            for key, item in self._cache[category].items()
        }
        
        async with self._lock:
            await asyncio.to_thread(
                path.write_text,
                json.dumps(data, indent=2, default=str)
            )
    
    async def save(self, key: str, value: Any, category: str = "general") -> None:
        """Save a value to storage."""
        items = await self._load_category(category)
        
        if key in items:
            items[key] = self._update_memory_item(items[key], value)
        else:
            items[key] = self._create_memory_item(key, value, category)
        
        self._cache[category] = items
        await self._save_category(category)
        self._logger.debug(f"Saved {key} to {category}")
    
    async def load(self, key: str, category: str = "general") -> Optional[Any]:
        """Load a value from storage."""
        items = await self._load_category(category)
        item = items.get(key)
        return item.value if item else None
    
    async def delete(self, key: str, category: str = "general") -> bool:
        """Delete a value from storage."""
        items = await self._load_category(category)
        
        if key in items:
            del items[key]
            self._cache[category] = items
            await self._save_category(category)
            return True
        return False
    
    async def list_keys(self, category: str = "general") -> List[str]:
        """List all keys in a category."""
        items = await self._load_category(category)
        return list(items.keys())
    
    async def search(self, query: str, category: Optional[str] = None) -> List[MemoryItem]:
        """Search for items matching query."""
        results = []
        query_lower = query.lower()
        
        categories = [category] if category else await self._get_all_categories()
        
        for cat in categories:
            items = await self._load_category(cat)
            for item in items.values():
                if query_lower in item.key.lower():
                    results.append(item)
                elif isinstance(item.value, str) and query_lower in item.value.lower():
                    results.append(item)
        
        return results
    
    async def _get_all_categories(self) -> List[str]:
        """Get all category names."""
        return [
            p.stem for p in self._base_path.glob("*.json")
        ]