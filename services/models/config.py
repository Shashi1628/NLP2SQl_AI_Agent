# services/models/config.py
"""
Configuration management
"""
from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, Literal, Optional
import os
import yaml
from pydantic import BaseModel, Field, ValidationError

class ModelConfig(BaseModel):
    runtime: Literal["dummy", "ollama", "llamacpp"] = "ollama"
    name: str = "llama3.1:8b-instruct"
    quant: str = "Q5_K_M"              # ignored by Ollama but ok to keep
    host: str = "http://localhost:11434"
    temp_tools: float = 0.1
    temp_text: float = 0.5
    max_tokens: int = 2048

class DataConfig(BaseModel):
    backend: Literal["duckdb", "polars"] = "duckdb"
    persist_db: bool = True
    timezone: str = "America/New_York"
    currency: str = "USD"
    pii_masking: Literal["none", "last4", "hash"] = "last4"
    max_rows_returned: int = 5000
    sql_timeout_s: int = 15

class PerformanceConfig(BaseModel):
    cache_results: bool = True
    enable_gpu_dataframe: bool = False
    max_scan_mb: int = 1000

class SecurityConfig(BaseModel):
    sql_allowlist: bool = True
    network_blocked: bool = True

class Config(BaseModel):
    # Avoid pydantic “model_” namespace warnings in case of similarly named fields later
    model_config = {"protected_namespaces": ()}

    model: ModelConfig = Field(default_factory=ModelConfig)
    data: DataConfig = Field(default_factory=DataConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)

    @classmethod
    def defaults(cls) -> "Config":
        return cls()

    @classmethod
    def load_from_file(cls, config_path: Optional[str] = None) -> "Config":
        """
        Loads YAML if present & valid; otherwise returns defaults.
        Merges user config over defaults per section.
        Env var CONFIG_PATH overrides path; falls back to ./config.yaml.
        """
        path = Path(
            config_path
            or os.getenv("CONFIG_PATH", "config.yaml")
        )

        if not path.exists():
            return cls.defaults()

        try:
            with path.open("r", encoding="utf-8") as f:
                loaded = yaml.safe_load(f)
        except Exception:
            # unreadable/bad YAML -> defaults
            return cls.defaults()

        if not isinstance(loaded, dict):
            # empty file (None) or wrong type
            return cls.defaults()

        # Start from defaults, overlay loaded values
        base: Dict[str, Any] = cls.defaults().model_dump()

        def merge_section(key: str):
            if isinstance(loaded.get(key), dict):
                base[key] = {**base[key], **loaded[key]}

        for section in ("model", "data", "performance", "security"):
            merge_section(section)

        try:
            return cls(**base)
        except ValidationError:
            # if user provided invalid values, fall back to defaults
            return cls.defaults()

    def get_ollama_url(self) -> str:
        return os.getenv("OLLAMA_BASE_URL", self.model.host)

