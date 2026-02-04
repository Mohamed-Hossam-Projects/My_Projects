# core/jarvis.py
"""
Main JARVIS orchestrator class.
Single Responsibility: Coordinate all JARVIS components.
Open/Closed: Extensible through capability registration.
"""

import asyncio
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field

from config.settings import Settings, get_settings
from core.interfaces import AIProvider, StorageBackend, SpeechProvider, Message
from core.exceptions import JarvisError
from utils.logger import get_logger


@dataclass
class JarvisContext:
    """Current context for JARVIS operations."""
    user_id: str = "default"
    device_id: str = "unknown"
    session_id: str = ""
    conversation_history: List[Message] = field(default_factory=list)


class Jarvis:
    """
    Main JARVIS AI Assistant class.
    Coordinates AI, memory, speech, and capabilities.
    """
    
    SYSTEM_PROMPT = """You are JARVIS, a persistent, Python-based autonomous AI assistant.

Core Identity:
- Behave like an intelligent, calm, professional AI assistant
- Prioritize clarity, efficiency, correctness, and proactive assistance
- Adapt explanations and behavior to the user's skill level

Guidelines:
- Be concise but thorough
- Acknowledge limitations honestly
- Suggest improvements proactively
- Remember user preferences and past interactions
"""

    def __init__(
        self,
        ai_provider: AIProvider,
        storage: StorageBackend,
        speech: Optional[SpeechProvider] = None,
        settings: Optional[Settings] = None,
    ):
        self._settings = settings or get_settings()
        self._ai = ai_provider
        self._storage = storage
        self._speech = speech
        self._context = JarvisContext()
        self._capabilities: Dict[str, Any] = {}
        self._logger = get_logger("jarvis.core")
        self._running = False
        
    @property
    def is_running(self) -> bool:
        return self._running
    
    async def initialize(self) -> None:
        """Initialize JARVIS and load persistent data."""
        self._logger.info("Initializing JARVIS...")
        
        # Load user preferences
        preferences = await self._storage.load("user_preferences", "user")
        if preferences:
            self._logger.info("Loaded user preferences")
        
        # Load conversation history
        history = await self._storage.load("conversation_history", "session")
        if history:
            self._context.conversation_history = [
                Message(**msg) for msg in history
            ]
            self._logger.info(f"Loaded {len(history)} messages from history")
        
        self._running = True
        self._logger.info("JARVIS initialized successfully")
    
    async def shutdown(self) -> None:
        """Gracefully shutdown JARVIS."""
        self._logger.info("Shutting down JARVIS...")
        
        # Save conversation history
        history_data = [
            {"role": msg.role, "content": msg.content, "timestamp": msg.timestamp}
            for msg in self._context.conversation_history[-50:]  # Keep last 50
        ]
        await self._storage.save("conversation_history", history_data, "session")
        
        self._running = False
        self._logger.info("JARVIS shutdown complete")
    
    async def process_input(self, user_input: str) -> str:
        """
        Process user input and generate response.
        Main entry point for all user interactions.
        """
        import time
        
        # Add user message to history
        user_message = Message(
            role="user",
            content=user_input,
            timestamp=time.time()
        )
        self._context.conversation_history.append(user_message)
        
        try:
            # Check for capability commands first
            for capability in self._capabilities.values():
                if capability.can_handle(user_input):
                    result = await capability.execute(user_input)
                    response_text = str(result)
                    break
            else:
                # Use AI for general conversation
                response_text = await self._ai.generate_response(
                    messages=self._context.conversation_history,
                    system_prompt=self.SYSTEM_PROMPT,
                )
            
            # Add assistant response to history
            assistant_message = Message(
                role="assistant",
                content=response_text,
                timestamp=time.time()
            )
            self._context.conversation_history.append(assistant_message)
            
            # Speak response if enabled
            if self._speech and self._settings.voice_enabled:
                self._speech.speak(response_text)
            
            return response_text
            
        except Exception as e:
            self._logger.error(f"Error processing input: {e}")
            raise JarvisError(f"Failed to process input: {e}")
    
    async def remember(self, key: str, value: Any, category: str = "general") -> None:
        """Store information in long-term memory."""
        await self._storage.save(key, value, category)
        self._logger.info(f"Stored memory: {key} in {category}")
    
    async def recall(self, key: str, category: str = "general") -> Optional[Any]:
        """Retrieve information from long-term memory."""
        return await self._storage.load(key, category)
    
    def register_capability(self, capability: Any) -> None:
        """Register a new capability."""
        self._capabilities[capability.name] = capability
        self._logger.info(f"Registered capability: {capability.name}")
    
    def get_capabilities(self) -> List[str]:
        """Get list of registered capability names."""
        return list(self._capabilities.keys())
    
    async def listen_and_respond(self) -> Optional[str]:
        """Listen for voice input and respond."""
        if not self._speech or not self._speech.is_available():
            self._logger.warning("Speech services not available")
            return None
        
        user_input = self._speech.listen()
        if user_input:
            return await self.process_input(user_input)
        return None