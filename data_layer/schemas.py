"""
Data schemas and conventions for HelixIA.
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class DataFormat(str, Enum):
    """Supported data formats."""
    JSONL = "jsonl"
    PARQUET = "parquet"
    JSON = "json"
    TEXT = "text"


class DataType(str, Enum):
    """Data types."""
    RAW = "raw"
    PROCESSED = "processed"
    MODEL = "model"
    CHECKPOINT = "checkpoint"
    REPORT = "report"


# --- JSONL Schema ---

class JSONLRecord(BaseModel):
    """Standard JSONL record format."""
    id: str = Field(..., description="Unique record ID")
    text: str = Field(..., description="Text content")
    source: Optional[str] = Field(None, description="Data source")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")
    created_at: Optional[str] = Field(None, description="Creation timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "rec_001",
                "text": "Sample text content",
                "source": "web",
                "metadata": {"url": "https://example.com", "quality_score": 0.95},
                "created_at": "2025-01-15T10:30:00Z"
            }
        }


# --- Dataset Metadata Schema ---

class DatasetMetadata(BaseModel):
    """Dataset metadata schema."""
    name: str = Field(..., description="Dataset name")
    version: str = Field(..., description="Dataset version")
    type: DataType = Field(..., description="Data type")
    format: DataFormat = Field(..., description="File format")
    size_mb: float = Field(..., description="Size in MB")
    file_count: int = Field(..., description="Number of files")
    record_count: Optional[int] = Field(None, description="Number of records")
    path: str = Field(..., description="Storage path")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation time")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


# --- Model Metadata Schema ---

class ModelMetadata(BaseModel):
    """Model metadata schema."""
    name: str = Field(..., description="Model name")
    version: str = Field(..., description="Model version")
    architecture: str = Field(..., description="Model architecture")
    size_mb: float = Field(..., description="Size in MB")
    parameters: Optional[int] = Field(None, description="Number of parameters")
    path: str = Field(..., description="Storage path")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation time")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


# --- Naming Conventions ---

class DataConventions:
    """Data naming and structure conventions."""
    
    @staticmethod
    def raw_data_filename(source: str, date: Optional[str] = None) -> str:
        """
        Generate raw data filename.
        
        Format: raw_{source}_{date}.jsonl
        Example: raw_web_2025_01_15.jsonl
        """
        if not date:
            date = datetime.utcnow().strftime("%Y_%m_%d")
        return f"raw_{source}_{date}.jsonl"
    
    @staticmethod
    def processed_data_filename(name: str, version: str = "v1") -> str:
        """
        Generate processed data filename.
        
        Format: clean_{name}_{version}.jsonl
        Example: clean_python_coding_v1.jsonl
        """
        return f"clean_{name}_{version}.jsonl"
    
    @staticmethod
    def model_directory_name(name: str, version: str) -> str:
        """
        Generate model directory name.
        
        Format: {name}_{version}
        Example: llama2_finetuned_v1
        """
        return f"{name}_{version}"
    
    @staticmethod
    def checkpoint_filename(epoch: int, step: int) -> str:
        """
        Generate checkpoint filename.
        
        Format: checkpoint_epoch_{epoch}_step_{step}.pt
        Example: checkpoint_epoch_5_step_1000.pt
        """
        return f"checkpoint_epoch_{epoch}_step_{step}.pt"
    
    @staticmethod
    def report_filename(cycle_id: str, report_type: str = "evaluation") -> str:
        """
        Generate report filename.
        
        Format: {report_type}_{cycle_id}.json
        Example: evaluation_cycle_001.json
        """
        return f"{report_type}_{cycle_id}.json"


# --- Validation Functions ---

def validate_jsonl_file(file_path: str) -> bool:
    """
    Validate JSONL file format.
    
    Args:
        file_path: Path to JSONL file
        
    Returns:
        True if valid, False otherwise
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    import json
                    record = json.loads(line)
                    # Basic validation
                    if not isinstance(record, dict):
                        return False
                    if 'text' not in record and 'id' not in record:
                        return False
                except json.JSONDecodeError:
                    return False
        return True
    except Exception:
        return False


def validate_metadata(metadata: Dict, schema_type: str) -> bool:
    """
    Validate metadata against schema.
    
    Args:
        metadata: Metadata dictionary
        schema_type: Schema type (dataset, model)
        
    Returns:
        True if valid, False otherwise
    """
    try:
        if schema_type == "dataset":
            DatasetMetadata(**metadata)
        elif schema_type == "model":
            ModelMetadata(**metadata)
        else:
            return False
        return True
    except Exception:
        return False

