# services/speech/speech_service.py
"""
Speech service implementation using pyttsx3 and SpeechRecognition.
Single Responsibility: Handle speech I/O.
"""

from typing import Optional
from services.speech.speech_interface import BaseSpeechService
from config.settings import get_settings
from utils.logger import get_logger


class SpeechService(BaseSpeechService):
    """Speech service using pyttsx3 and SpeechRecognition."""
    
    def __init__(self):
        super().__init__()
        self._settings = get_settings()
        self._logger = get_logger("jarvis.speech")
        self._engine = None
        self._recognizer = None
        self._microphone = None
        self._tts_available = False
        self._stt_available = False
        self._initialize()
    
    def _initialize(self) -> None:
        """Initialize speech components."""
        # Initialize TTS
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine.setProperty('rate', self._settings.voice_rate)
            self._tts_available = True
            self._available = True
            self._logger.info("Text-to-speech initialized")
        except Exception as e:
            self._logger.warning(f"TTS initialization failed: {e}")
        
        # Initialize STT
        try:
            import speech_recognition as sr
            self._recognizer = sr.Recognizer()
            self._microphone = sr.Microphone()
            self._stt_available = True
            self._logger.info("Speech recognition initialized")
        except Exception as e:
            self._logger.warning(f"STT initialization failed: {e}")
    
    def speak(self, text: str) -> None:
        """Convert text to speech."""
        if not self._engine or not self._tts_available:
            self._logger.warning("TTS not available")
            return
        
        try:
            self._engine.say(text)
            self._engine.runAndWait()
        except Exception as e:
            self._logger.error(f"Speech synthesis failed: {e}")
    
    def listen(self, timeout: Optional[float] = None) -> Optional[str]:
        """Listen for speech and convert to text."""
        if not self._recognizer or not self._microphone or not self._stt_available:
            self._logger.warning("STT not available")
            return None
        
        try:
            import speech_recognition as sr
            
            with self._microphone as source:
                self._logger.info("Listening...")
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self._recognizer.listen(
                    source,
                    timeout=timeout or 5,
                    phrase_time_limit=15
                )
            
            text = self._recognizer.recognize_google(audio)
            self._logger.info(f"Recognized: {text}")
            return text
            
        except sr.WaitTimeoutError:
            self._logger.debug("Listen timeout")
            return None
        except sr.UnknownValueError:
            self._logger.debug("Could not understand audio")
            return None
        except Exception as e:
            self._logger.error(f"Speech recognition failed: {e}")
            return None

    def is_tts_available(self) -> bool:
        return bool(self._tts_available)

    def is_stt_available(self) -> bool:
        return bool(self._stt_available)