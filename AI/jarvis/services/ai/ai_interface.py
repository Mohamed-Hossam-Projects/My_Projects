# services/ai/ai_interface.py
"""
AI Service facade.
Facade Pattern: Simplified interface to AI operations.
"""

from typing import List, Optional
from core.interfaces import AIProvider, Message


class AIService:
    """
    High-level AI service that wraps an AI provider.
    Provides additional functionality like prompt management.
    """
    
    def __init__(self, provider: AIProvider):
        self._provider = provider
    
    async def chat(
        self,
        messages: List[Message],
        system_prompt: Optional[str] = None
    ) -> str:
        """Send messages and get a response."""
        return await self._provider.generate_response(
            messages=messages,
            system_prompt=system_prompt or "",
        )
    
    async def generate_code(
        self,
        description: str,
        language: str = "python"
    ) -> str:
        """Generate code from description."""
        return await self._provider.generate_code(
            prompt=description,
            language=language
        )
    
    async def summarize(self, text: str, max_length: int = 200) -> str:
        """Summarize text."""
        messages = [
            Message(
                role="user",
                content=f"Summarize the following in {max_length} characters or less:\n\n{text}"
            )
        ]
        return await self._provider.generate_response(
            messages=messages,
            system_prompt="You are a concise summarizer."
        )