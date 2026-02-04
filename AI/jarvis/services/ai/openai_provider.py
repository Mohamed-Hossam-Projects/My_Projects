# services/ai/openai_provider.py
"""
OpenAI API provider implementation.
Single Responsibility: Handle OpenAI API communication.
"""

from typing import List, Optional
import asyncio

from core.interfaces import AIProvider, Message
from core.exceptions import AIProviderError
from config.settings import get_settings
from utils.logger import get_logger


class OpenAIProvider(AIProvider):
    """OpenAI API implementation of AIProvider."""
    
    def __init__(self, api_key: Optional[str] = None):
        self._settings = get_settings()
        self._api_key = api_key or self._settings.openai_api_key
        self._logger = get_logger("jarvis.ai.openai")
        self._client = None
        
        if not self._api_key:
            self._logger.warning("OpenAI API key not configured")
    
    def _get_client(self):
        """Lazy initialization of OpenAI client."""
        if self._client is None:
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=self._api_key)
            except ImportError:
                raise AIProviderError("OpenAI package not installed")
        return self._client
    
    async def generate_response(
        self,
        messages: List[Message],
        system_prompt: str,
        **kwargs
    ) -> str:
        """Generate a response using OpenAI API."""
        if not self._api_key:
            return self._get_fallback_response()
        
        try:
            client = self._get_client()
            
            # Build message list
            api_messages = [{"role": "system", "content": system_prompt}]
            for msg in messages[-20:]:  # Limit context
                api_messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
            
            response = await client.chat.completions.create(
                model=kwargs.get("model", self._settings.ai_model),
                messages=api_messages,
                temperature=kwargs.get("temperature", self._settings.ai_temperature),
                max_tokens=kwargs.get("max_tokens", self._settings.ai_max_tokens),
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            self._logger.error(f"OpenAI API error: {e}")
            raise AIProviderError(f"Failed to generate response: {e}")
    
    async def generate_code(
        self,
        prompt: str,
        language: str = "python"
    ) -> str:
        """Generate code using OpenAI API."""
        messages = [
            Message(
                role="user",
                content=f"Generate clean, well-documented {language} code for: {prompt}"
            )
        ]
        system_prompt = f"""You are an expert {language} developer.
Generate clean, efficient, and well-documented code.
Only output the code, no explanations unless critical."""
        
        return await self.generate_response(messages, system_prompt)
    
    def _get_fallback_response(self) -> str:
        """Return fallback response when API is unavailable."""
        return (
            "I apologize, but my AI capabilities are currently limited. "
            "Please ensure the OpenAI API key is configured correctly."
        )