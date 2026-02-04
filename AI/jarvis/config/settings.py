# config/settings.py
"""
Configuration management for JARVIS.
Single Responsibility: Handle all configuration loading and validation.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


@dataclass
class Settings:
    """Immutable configuration settings."""
    
    # API Keys
    openai_api_key: Optional[str] = None
    
    # Paths
    base_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent)
    memory_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "data" / "memory")
    logs_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "data" / "logs")
    
    # AI Settings
    ai_model: str = "gpt-4"
    ai_temperature: float = 0.7
    ai_max_tokens: int = 2000
    
    # Voice Settings
    voice_enabled: bool = True
    voice_rate: int = 175
    
    # Memory Settings
    memory_backend: str = "json"  # Options: "json", "sqlite"
    
    # Assistant Identity
    assistant_name: str = "JARVIS"
    
    def __post_init__(self):
        """Create necessary directories."""
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings singleton."""
    global _settings
    
    if _settings is None:
        load_dotenv()
        _settings = Settings(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            ai_model=os.getenv("AI_MODEL", "gpt-4"),
            voice_enabled=os.getenv("VOICE_ENABLED", "true").lower() == "true",
        )
    
    return _settings