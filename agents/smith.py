import logging
import yaml
import json
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pathlib import Path
from pydantic import BaseModel, Field
from jinja2 import Environment, FileSystemLoader, Template

# Configure logger
logger = logging.getLogger("SmithAgent")
logging.basicConfig(level=logging.INFO)

# --- Schemas ---

class SmithJob(BaseModel):
    """Input schema for a model configuration job."""
    job_id: str = Field(..., description="Unique identifier for the job")
    model_family: str = Field(..., description="Model family (gpt, llama, bert)")
    model_size: str = Field(..., description="Model size (small, medium, large, xl)")
    training_params: Dict[str, Any] = Field(default_factory=dict, description="Training hyperparameters")

class ModelConfig(BaseModel):
    """Output schema for generated model configuration."""
    model_family: str
    model_size: str
    architecture_config: Dict[str, Any]
    training_config: str  # YAML string
    deepspeed_config: str  # JSON string
    metadata: Dict[str, Any] = Field(default_factory=dict)

# --- Architecture Registry ---

class BaseArchitecture(ABC):
    """Abstract base class for model architectures."""
    
    @abstractmethod
    def get_config(self, size: str) -> Dict[str, Any]:
        """Returns architecture configuration for the given size."""
        pass
    
    @abstractmethod
    def get_supported_sizes(self) -> list[str]:
        """Returns list of supported model sizes."""
        pass

class GPTArchitecture(BaseArchitecture):
    """GPT-style decoder-only transformer architecture."""
    
    CONFIGS = {
        "small": {
            "num_layers": 12,
            "hidden_size": 768,
            "num_attention_heads": 12,
            "vocab_size": 50257,
            "intermediate_size": 3072,
        },
        "medium": {
            "num_layers": 24,
            "hidden_size": 1024,
            "num_attention_heads": 16,
            "vocab_size": 50257,
            "intermediate_size": 4096,
        },
        "large": {
            "num_layers": 36,
            "hidden_size": 1280,
            "num_attention_heads": 20,
            "vocab_size": 50257,
            "intermediate_size": 5120,
        },
        "xl": {
            "num_layers": 48,
            "hidden_size": 1600,
            "num_attention_heads": 25,
            "vocab_size": 50257,
            "intermediate_size": 6400,
        }
    }
    
    def get_config(self, size: str) -> Dict[str, Any]:
        if size not in self.CONFIGS:
            raise ValueError(f"Unsupported size '{size}' for GPT. Supported: {self.get_supported_sizes()}")
        return {**self.CONFIGS[size], "model_architecture": "gpt"}
    
    def get_supported_sizes(self) -> list[str]:
        return list(self.CONFIGS.keys())

class LLaMAArchitecture(BaseArchitecture):
    """LLaMA-style architecture with grouped-query attention."""
    
    CONFIGS = {
        "small": {  # ~1B params
            "num_layers": 22,
            "hidden_size": 2048,
            "num_attention_heads": 16,
            "num_key_value_heads": 4,
            "vocab_size": 32000,
            "intermediate_size": 5632,
        },
        "medium": {  # ~7B params
            "num_layers": 32,
            "hidden_size": 4096,
            "num_attention_heads": 32,
            "num_key_value_heads": 8,
            "vocab_size": 32000,
            "intermediate_size": 11008,
        },
        "large": {  # ~13B params
            "num_layers": 40,
            "hidden_size": 5120,
            "num_attention_heads": 40,
            "num_key_value_heads": 10,
            "vocab_size": 32000,
            "intermediate_size": 13824,
        },
    }
    
    def get_config(self, size: str) -> Dict[str, Any]:
        if size not in self.CONFIGS:
            raise ValueError(f"Unsupported size '{size}' for LLaMA. Supported: {self.get_supported_sizes()}")
        return {**self.CONFIGS[size], "model_architecture": "llama"}
    
    def get_supported_sizes(self) -> list[str]:
        return list(self.CONFIGS.keys())

class BERTArchitecture(BaseArchitecture):
    """BERT-style encoder-only architecture."""
    
    CONFIGS = {
        "small": {  # BERT-base
            "num_layers": 12,
            "hidden_size": 768,
            "num_attention_heads": 12,
            "vocab_size": 30522,
            "intermediate_size": 3072,
        },
        "large": {  # BERT-large
            "num_layers": 24,
            "hidden_size": 1024,
            "num_attention_heads": 16,
            "vocab_size": 30522,
            "intermediate_size": 4096,
        },
    }
    
    def get_config(self, size: str) -> Dict[str, Any]:
        if size not in self.CONFIGS:
            raise ValueError(f"Unsupported size '{size}' for BERT. Supported: {self.get_supported_sizes()}")
        return {**self.CONFIGS[size], "model_architecture": "bert"}
    
    def get_supported_sizes(self) -> list[str]:
        return list(self.CONFIGS.keys())

# --- Agent Logic ---

class SmithAgent:
    """Model configuration generator agent."""
    
    ARCHITECTURE_REGISTRY: Dict[str, BaseArchitecture] = {
        "gpt": GPTArchitecture(),
        "llama": LLaMAArchitecture(),
        "bert": BERTArchitecture(),
    }
    
    def __init__(self, templates_dir: Optional[Path] = None):
        if templates_dir is None:
            templates_dir = Path(__file__).parent.parent / "configs" / "templates"
        
        self.templates_dir = Path(templates_dir)
        self.jinja_env = Environment(loader=FileSystemLoader(str(self.templates_dir)))
    
    def forge(self, job: SmithJob) -> ModelConfig:
        """
        Generates model configuration based on the job specification.
        """
        logger.info(f"Forging config for job {job.job_id}: {job.model_family}/{job.model_size}")
        
        # 1. Get architecture config
        arch_config = self._get_architecture(job.model_family, job.model_size)
        
        # 2. Merge with training params
        training_context = {**arch_config, **job.training_params}
        
        # 3. Render templates
        training_yaml = self._render_template("training_config.yaml.j2", training_context)
        deepspeed_json = self._render_template("deepspeed_config.json.j2", training_context)
        
        # 4. Validate (basic check)
        self._validate_config(training_yaml, deepspeed_json)
        
        return ModelConfig(
            model_family=job.model_family,
            model_size=job.model_size,
            architecture_config=arch_config,
            training_config=training_yaml,
            deepspeed_config=deepspeed_json,
            metadata={
                "job_id": job.job_id,
                "templates_used": ["training_config.yaml.j2", "deepspeed_config.json.j2"]
            }
        )
    
    def _get_architecture(self, family: str, size: str) -> Dict[str, Any]:
        """Retrieves architecture configuration from registry."""
        family_lower = family.lower()
        if family_lower not in self.ARCHITECTURE_REGISTRY:
            raise ValueError(f"Unknown model family '{family}'. Supported: {list(self.ARCHITECTURE_REGISTRY.keys())}")
        
        arch = self.ARCHITECTURE_REGISTRY[family_lower]
        return arch.get_config(size)
    
    def _render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Renders a Jinja2 template with the given context."""
        try:
            template = self.jinja_env.get_template(template_name)
            return template.render(**context)
        except Exception as e:
            logger.error(f"Failed to render template '{template_name}': {e}")
            raise
    
    def _validate_config(self, training_yaml: str, deepspeed_json: str) -> None:
        """Validates generated configurations."""
        try:
            yaml.safe_load(training_yaml)
            json.loads(deepspeed_json)
        except Exception as e:
            raise ValueError(f"Generated config is invalid: {e}")

if __name__ == "__main__":
    # Simple test run
    agent = SmithAgent()
    
    job = SmithJob(
        job_id="test-001",
        model_family="llama",
        model_size="small",
        training_params={
            "train_data_path": "/data/train.jsonl",
            "output_dir": "/checkpoints",
            "max_steps": 10000,
            "learning_rate": 3e-4,
            "train_batch_size": 128,
            "micro_batch_size": 4,
            "gradient_accumulation_steps": 32,
            "zero_stage": 2,
            "total_steps": 10000,
            "use_bf16": True,
        }
    )
    
    config = agent.forge(job)
    print(f"Generated config for {config.model_family}/{config.model_size}")
    print(f"\nTraining Config:\n{config.training_config}")
    print(f"\nDeepSpeed Config:\n{config.deepspeed_config}")
