# memory/storage/base_storage.py
"""
Base storage implementation with common functionality.
Liskov Substitution: All storage backends are interchangeable.
"""

from abc import ABC
from typing import Any, Optional, List
import time

from core.interfaces import StorageBackend, MemoryItem


class BaseStorage(StorageBackend, ABC):
    """Base class for storage backends with common utilities."""
    
    def _create_memory_item(
        self,
        key: str,
        value: Any,
        category: str,
        version: int = 1
    ) -> MemoryItem:
        """Create a new memory item."""
        now = time.time()
        return MemoryItem(
            key=key,
            value=value,
            category=category,
            created_at=now,
            updated_at=now,
            version=version
        )
    
    def _update_memory_item(
        self,
        item: MemoryItem,
        value: Any
    ) -> MemoryItem:
        """Update an existing memory item."""
        return MemoryItem(
            key=item.key,
            value=value,
            category=item.category,
            created_at=item.created_at,
            updated_at=time.time(),
            version=item.version + 1
        )