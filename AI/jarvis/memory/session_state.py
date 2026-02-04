# memory/session_state.py
"""
Session state management for cross-device continuity.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
import time
import uuid

from core.interfaces import Message


@dataclass
class SessionState:
    """Represents the current session state."""
    
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = "default"
    device_id: str = "unknown"
    started_at: float = field(default_factory=time.time)
    last_activity: float = field(default_factory=time.time)
    conversation_history: List[Message] = field(default_factory=list)
    context_data: Dict[str, Any] = field(default_factory=dict)
    
    def update_activity(self) -> None:
        """Update last activity timestamp."""
        self.last_activity = time.time()
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to conversation history."""
        self.conversation_history.append(
            Message(role=role, content=content, timestamp=time.time())
        )
        self.update_activity()
    
    def set_context(self, key: str, value: Any) -> None:
        """Set a context value."""
        self.context_data[key] = value
    
    def get_context(self, key: str, default: Any = None) -> Any:
        """Get a context value."""
        return self.context_data.get(key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "device_id": self.device_id,
            "started_at": self.started_at,
            "last_activity": self.last_activity,
            "conversation_history": [
                {"role": m.role, "content": m.content, "timestamp": m.timestamp}
                for m in self.conversation_history
            ],
            "context_data": self.context_data,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionState":
        """Create from dictionary."""
        history = [
            Message(**msg) for msg in data.get("conversation_history", [])
        ]
        return cls(
            session_id=data.get("session_id", str(uuid.uuid4())),
            user_id=data.get("user_id", "default"),
            device_id=data.get("device_id", "unknown"),
            started_at=data.get("started_at", time.time()),
            last_activity=data.get("last_activity", time.time()),
            conversation_history=history,
            context_data=data.get("context_data", {}),
        )