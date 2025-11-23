import pytest
import yaml
import json
from agents.smith import SmithAgent, SmithJob, GPTArchitecture, LLaMAArchitecture, BERTArchitecture

@pytest.fixture
def agent():
    return SmithAgent()

@pytest.fixture
def sample_job():
    return SmithJob(
        job_id="test-001",
        model_family="gpt",
        model_size="small",
        training_params={
            "train_data_path": "/data/train.jsonl",
            "output_dir": "/checkpoints",
            "max_steps": 1000,
            "learning_rate": 1e-4,
            "train_batch_size": 64,
            "micro_batch_size": 2,
            "gradient_accumulation_steps": 32,
            "zero_stage": 2,
            "total_steps": 1000,
            "use_fp16": True,
        }
    )

def test_architecture_registry_gpt():
    """Test GPT architecture registry."""
    arch = GPTArchitecture()
    config = arch.get_config("small")
    
    assert config["num_layers"] == 12
    assert config["hidden_size"] == 768
    assert config["num_attention_heads"] == 12
    assert config["model_architecture"] == "gpt"

def test_architecture_registry_llama():
    """Test LLaMA architecture registry."""
    arch = LLaMAArchitecture()
    config = arch.get_config("medium")
    
    assert config["num_layers"] == 32
    assert config["hidden_size"] == 4096
    assert config["num_key_value_heads"] == 8
    assert config["model_architecture"] == "llama"

def test_architecture_registry_bert():
    """Test BERT architecture registry."""
    arch = BERTArchitecture()
    config = arch.get_config("large")
    
    assert config["num_layers"] == 24
    assert config["hidden_size"] == 1024
    assert config["model_architecture"] == "bert"

def test_invalid_model_family(agent):
    """Test error handling for invalid model family."""
    job = SmithJob(
        job_id="test-invalid",
        model_family="invalid_family",
        model_size="small",
        training_params={}
    )
    
    with pytest.raises(ValueError, match="Unknown model family"):
        agent.forge(job)

def test_invalid_model_size(agent):
    """Test error handling for invalid model size."""
    job = SmithJob(
        job_id="test-invalid",
        model_family="gpt",
        model_size="invalid_size",
        training_params={}
    )
    
    with pytest.raises(ValueError, match="Unsupported size"):
        agent.forge(job)

def test_config_generation(agent, sample_job):
    """Test full config generation pipeline."""
    config = agent.forge(sample_job)
    
    assert config.model_family == "gpt"
    assert config.model_size == "small"
    assert isinstance(config.architecture_config, dict)
    assert isinstance(config.training_config, str)
    assert isinstance(config.deepspeed_config, str)
    
    # Validate YAML
    training_dict = yaml.safe_load(config.training_config)
    assert training_dict["model"]["architecture"] == "gpt"
    assert training_dict["training"]["max_steps"] == 1000
    
    # Validate JSON
    deepspeed_dict = json.loads(config.deepspeed_config)
    assert deepspeed_dict["train_batch_size"] == 64
    assert deepspeed_dict["zero_optimization"]["stage"] == 2

def test_template_rendering_with_optional_params(agent):
    """Test template rendering with optional parameters."""
    job = SmithJob(
        job_id="test-optional",
        model_family="llama",
        model_size="small",
        training_params={
            "train_data_path": "/data/train.jsonl",
            "val_data_path": "/data/val.jsonl",  # Optional
            "output_dir": "/checkpoints",
            "max_steps": 5000,
            "learning_rate": 2e-4,
            "train_batch_size": 32,
            "micro_batch_size": 1,
            "gradient_accumulation_steps": 32,
            "zero_stage": 3,
            "total_steps": 5000,
            "use_bf16": True,
        }
    )
    
    config = agent.forge(job)
    training_dict = yaml.safe_load(config.training_config)
    
    assert "val_path" in training_dict["data"]
    assert training_dict["data"]["val_path"] == "/data/val.jsonl"

def test_supported_sizes(agent):
    """Test that all architectures report supported sizes."""
    for family_name, arch in agent.ARCHITECTURE_REGISTRY.items():
        sizes = arch.get_supported_sizes()
        assert len(sizes) > 0
        assert isinstance(sizes, list)
