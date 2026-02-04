# services/speech/__init__.py
from .speech_interface import BaseSpeechService
from .speech_service import SpeechService

__all__ = ["BaseSpeechService", "SpeechService"]