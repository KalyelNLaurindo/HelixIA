from pathlib import Path
from typing import Optional
from pydantic import BaseModel
import os

class HelixConfig(BaseModel):
    """HelixIA system configuration."""
    # Paths
    data_dir: Path = Path("data")
    raw_data_dir: Path = Path("data/raw")
    processed_data_dir: Path = Path("data/processed")
    output_dir: Path = Path("data/output")
    models_dir: Path = Path("data/output/models")
    checkpoints_dir: Path = Path("data/output/checkpoints")
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Logging
    log_level: str = "INFO"
    log_dir: Path = Path("logs")
    
    # Pipeline
    max_cycles: int = 10
    auto_deploy: bool = False
    
    @classmethod
    def from_env(cls) -> "HelixConfig":
        """Load configuration from environment variables."""
        return cls(
            api_host=os.getenv("HELIX_API_HOST", "0.0.0.0"),
            api_port=int(os.getenv("HELIX_API_PORT", "8000")),
            log_level=os.getenv("HELIX_LOG_LEVEL", "INFO"),
            max_cycles=int(os.getenv("HELIX_MAX_CYCLES", "10")),
            auto_deploy=os.getenv("HELIX_AUTO_DEPLOY", "false").lower() == "true"
        )

# Global config instance
config = HelixConfig.from_env()
