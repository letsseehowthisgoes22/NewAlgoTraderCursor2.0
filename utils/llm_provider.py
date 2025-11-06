"""
Unified LLM Provider
Supports OpenAI, Anthropic, and Grok APIs with native integrations.
"""
import asyncio
import aiohttp
from typing import Dict, Any, Optional
import json
import logging


class LLMProvider:
    """Unified LLM provider supporting multiple APIs."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_keys = config.get('api_keys', {})
        self.llm_config = config.get('llm', {})
        self.provider = self.llm_config.get('provider', 'anthropic')
        self.logger = logging.getLogger('llm_provider')
        
    async def call(self, prompt: str, system_prompt: Optional[str] = None, 
                   model: Optional[str] = None, temperature: Optional[float] = None,
                   max_tokens: Optional[int] = None, **kwargs) -> str:
        """Call LLM API with unified interface."""
        
        if self.provider == 'openai':
            return await self._call_openai(prompt, system_prompt, model, temperature, max_tokens, **kwargs)
        elif self.provider == 'anthropic':
            return await self._call_anthropic(prompt, system_prompt, model, temperature, max_tokens, **kwargs)
        elif self.provider == 'grok':
            return await self._call_grok(prompt, system_prompt, model, temperature, max_tokens, **kwargs)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")
    
    async def _call_openai(self, prompt: str, system_prompt: Optional[str] = None,
                          model: Optional[str] = None, temperature: Optional[float] = None,
                          max_tokens: Optional[int] = None, **kwargs) -> str:
        """Call OpenAI API."""
        api_key = self.api_keys.get('openai')
        if not api_key:
            raise ValueError("OpenAI API key not configured")
        
        model = model or self.llm_config.get('model', 'gpt-4o')
        temperature = temperature or self.llm_config.get('temperature', 0.3)
        max_tokens = max_tokens or self.llm_config.get('max_tokens', 4000)
        
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    return data['choices'][0]['message']['content']
                else:
                    error_text = await response.text()
                    self.logger.error(f"OpenAI API error: {response.status} - {error_text}")
                    raise Exception(f"OpenAI API error: {response.status}")
    
    async def _call_anthropic(self, prompt: str, system_prompt: Optional[str] = None,
                             model: Optional[str] = None, temperature: Optional[float] = None,
                             max_tokens: Optional[int] = None, **kwargs) -> str:
        """Call Anthropic Claude API."""
        api_key = self.api_keys.get('anthropic')
        if not api_key:
            raise ValueError("Anthropic API key not configured")
        
        model = model or self.llm_config.get('model', 'claude-sonnet-4')
        temperature = temperature or self.llm_config.get('temperature', 0.3)
        max_tokens = max_tokens or self.llm_config.get('max_tokens', 4000)
        
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        # Claude uses system parameter, not system message in messages
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
            **kwargs
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        # Handle Claude Connections if configured
        connections = self.api_keys.get('anthropic_connections', [])
        if connections:
            payload["tools"] = [{"type": "connection", "id": conn_id} for conn_id in connections]
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    # Claude returns content in blocks
                    content = ""
                    for block in data.get('content', []):
                        if block.get('type') == 'text':
                            content += block.get('text', '')
                    return content
                else:
                    error_text = await response.text()
                    self.logger.error(f"Anthropic API error: {response.status} - {error_text}")
                    raise Exception(f"Anthropic API error: {response.status}")
    
    async def _call_grok(self, prompt: str, system_prompt: Optional[str] = None,
                        model: Optional[str] = None, temperature: Optional[float] = None,
                        max_tokens: Optional[int] = None, **kwargs) -> str:
        """Call Grok API (xAI) with Twitter integration."""
        api_key = self.api_keys.get('grok')
        if not api_key:
            raise ValueError("Grok API key not configured")
        
        model = model or self.llm_config.get('model', 'grok-beta')
        temperature = temperature or self.llm_config.get('temperature', 0.3)
        max_tokens = max_tokens or self.llm_config.get('max_tokens', 4000)
        
        # Grok API endpoint (xAI)
        url = "https://api.x.ai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        # Grok has built-in Twitter access - can query Twitter in prompts
        # Example: "Search Twitter for recent mentions of $SPY and analyze sentiment"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    return data['choices'][0]['message']['content']
                else:
                    error_text = await response.text()
                    self.logger.error(f"Grok API error: {response.status} - {error_text}")
                    raise Exception(f"Grok API error: {response.status}")

