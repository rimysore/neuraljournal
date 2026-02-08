"""
LLM Service for NeuralJournal using Groq API.
Handles all LLM inference requests.
"""
from groq import Groq, AsyncGroq
from typing import List, Dict, Any, Optional
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with Groq LLM API."""
    
    def __init__(self):
        """Initialize Groq client."""
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.async_client = AsyncGroq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
        logger.info(f"LLM Service initialized with model: {self.model}")
    
    async def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> str:
        """
        Generate completion from LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream response
            
        Returns:
            Generated text response
        """
        try:
            temp = temperature if temperature is not None else settings.AGENT_TEMPERATURE
            tokens = max_tokens if max_tokens is not None else settings.AGENT_MAX_TOKENS
            
            logger.debug(f"Generating completion with {len(messages)} messages")
            
            response = await self.async_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temp,
                max_tokens=tokens,
                stream=stream
            )
            
            if stream:
                return response  # Return streaming response object
            
            content = response.choices[0].message.content
            logger.debug(f"Generated {len(content)} characters")
            
            return content
            
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            raise
    
    def generate_sync(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Synchronous version of generate.
        
        Args:
            messages: List of message dicts
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text response
        """
        try:
            temp = temperature if temperature is not None else settings.AGENT_TEMPERATURE
            tokens = max_tokens if max_tokens is not None else settings.AGENT_MAX_TOKENS
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temp,
                max_tokens=tokens
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error in sync LLM generation: {e}")
            raise
    
    async def generate_with_system(
        self,
        system_prompt: str,
        user_message: str,
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate with system prompt and user message.
        
        Args:
            system_prompt: System instruction
            user_message: User's message
            temperature: Sampling temperature
            
        Returns:
            Generated response
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        return await self.generate(messages, temperature=temperature)
    
    async def count_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        This is a rough estimation.
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Estimated token count
        """
        # Rough estimation: ~4 characters per token
        return len(text) // 4
    
    def format_messages(
        self,
        conversation: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """
        Format conversation history for LLM.
        
        Args:
            conversation: List of message dicts
            system_prompt: Optional system prompt to prepend
            
        Returns:
            Formatted messages list
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.extend(conversation)
        
        return messages


# Global LLM service instance
llm_service = LLMService()
