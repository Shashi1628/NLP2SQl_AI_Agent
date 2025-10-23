"""
Model runtime abstraction for local LLMs
"""
import json
import asyncio
from typing import Dict, Any, Optional, List
import httpx
from abc import ABC, abstractmethod

from .config import Config


class LLM(ABC):
    """Abstract base class for LLM runtime"""
    
    @abstractmethod
    async def generate(
        self, 
        prompt: str, 
        stop: List[str] = None, 
        json_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.1
    ) -> str:
        """Generate text from prompt"""
        pass


class OllamaRuntime(LLM):
    """Ollama runtime implementation"""
    
    def __init__(self, config: Config):
        self.config = config
        self.base_url = config.get_ollama_url()
        self.model_name = config.model.name
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def generate(
        self, 
        prompt: str, 
        stop: List[str] = None, 
        json_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.1
    ) -> str:
        """Generate text using Ollama API"""
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "stop": stop or [],
                    "num_predict": self.config.model.max_tokens
                }
            }
            
            if json_schema:
                payload["format"] = "json"
                payload["options"]["json_schema"] = json_schema
            
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
            
        except Exception as e:
            raise RuntimeError(f"Ollama generation failed: {e}")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


class ModelRuntime:
    """Model runtime factory and manager"""
    
    def __init__(self, config: Config):
        self.config = config
        self.runtime: Optional[LLM] = None
        self._initialize_runtime()
    
    def _initialize_runtime(self):
        """Initialize the appropriate runtime based on config"""
        if self.config.model.runtime == "ollama":
            self.runtime = OllamaRuntime(self.config)
        else:
            raise ValueError(f"Unsupported runtime: {self.config.model.runtime}")
    
    async def generate_tools(
        self, 
        prompt: str, 
        stop: List[str] = None, 
        json_schema: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate with tool-calling temperature"""
        return await self.runtime.generate(
            prompt=prompt,
            stop=stop,
            json_schema=json_schema,
            temperature=self.config.model.temp_tools
        )
    
    async def generate_text(
        self, 
        prompt: str, 
        stop: List[str] = None
    ) -> str:
        """Generate with text temperature"""
        return await self.runtime.generate(
            prompt=prompt,
            stop=stop,
            temperature=self.config.model.temp_text
        )
    
    async def close(self):
        """Close the runtime"""
        if self.runtime and hasattr(self.runtime, 'close'):
            await self.runtime.close()


