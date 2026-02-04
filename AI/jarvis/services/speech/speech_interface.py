# services/speech/speech_interface.py
"""
Base speech service implementation.
"""

from abc import ABC
from typing import Optional
from core.interfaces import SpeechProvider


class BaseSpeechService(SpeechProvider, ABC):
    """Base class for speech services."""
    
    def __init__(self):
        self._available = False
    
    def is_available(self) -> bool:
        return self._available