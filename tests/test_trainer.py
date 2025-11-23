import pytest
import json
import torch
from pathlib import Path
from agents.trainer import TrainerAgent, TrainingJob, TrainingResult
from unittest.mock import MagicMock, patch, Mock

@pytest.fixture
def agent():
    return TrainerAgent()

@pytest.fixture
def sample_job(tmp_path):
    # Create a mock dataset file
    dataset_path = tmp_path / "train.txt"
    dataset_path.write_text("This is a test sentence.\nAnother test sentence.\n")
    
    return TrainingJob(
        job_id="test-001",
        architecture_config={"pretrained_model": "gpt2"},
        deepspeed_config={
            "train_batch_size": 4,
            "train_micro_batch_size_per_gpu": 1,
            "gradient_accumulation_steps": 4,
            "optimizer": {
                "type": "AdamW",
                "params": {"lr": 1e-4}
            },
            "zero_optimization": {"stage": 0}
        },
        dataset_path=str(dataset_path),
        output_dir=str(tmp_path / "checkpoints"),
        max_steps=10,
        save_interval=5
    )

def test_training_job_schema():
    """Test TrainingJob schema validation."""
    job = TrainingJob(
        job_id="test",
        architecture_config={},
        deepspeed_config={},
        dataset_path="/path/to/data",
        output_dir="/path/to/output"
    )
    
    assert job.job_id == "test"
    assert job.max_steps == 1000  # Default value
    assert job.eval_interval == 100

def test_training_result_schema():
    """Test TrainingResult schema."""
    result = TrainingResult(
        job_id="test",
        checkpoint_path="/path/to/checkpoint",
        final_loss=0.5,
        total_steps=100,
        training_time_seconds=60.0
    )
    
    assert result.job_id == "test"
    assert result.final_loss == 0.5
    assert isinstance(result.metrics, dict)

@patch('agents.trainer.AutoModelForCausalLM.from_pretrained')
@patch('agents.trainer.AutoTokenizer.from_pretrained')
def test_model_initialization(mock_tokenizer, mock_model, agent):
    """Test model initialization."""
    mock_model.return_value = Mock()
    mock_tokenizer.return_value = Mock()
    mock_tokenizer.return_value.pad_token = None
    mock_tokenizer.return_value.eos_token = "<eos>"
    
    config = {"pretrained_model": "gpt2"}
    model, tokenizer = agent._initialize_model(config)
    
    mock_model.assert_called_once_with("gpt2")
    mock_tokenizer.assert_called_once_with("gpt2")
    assert tokenizer.pad_token == "<eos>"

def test_checkpoint_save(agent, tmp_path):
    """Test checkpoint save functionality."""
    # Mock model engine
    mock_engine = Mock()
    mock_engine.save_checkpoint = Mock()
    
    checkpoint_path = agent._save_checkpoint(
        mock_engine,
        str(tmp_path),
        step=100,
        metrics={"loss": 0.5}
    )
    
    assert "checkpoint-100" in checkpoint_path
    mock_engine.save_checkpoint.assert_called_once()
    
    # Verify metrics file was created
    metrics_file = Path(checkpoint_path) / "metrics.json"
    assert metrics_file.exists()
    
    with open(metrics_file) as f:
        saved_metrics = json.load(f)
    assert saved_metrics["loss"] == 0.5

def test_device_selection(agent):
    """Test that agent selects appropriate device."""
    assert agent.device in [torch.device("cuda"), torch.device("cpu")]

def test_deepspeed_fallback(agent):
    """Test that agent handles missing DeepSpeed gracefully."""
    mock_model = Mock()
    mock_model.parameters = Mock(return_value=[torch.nn.Parameter(torch.randn(10, 10))])
    
    ds_config = {
        "optimizer": {
            "params": {"lr": 1e-4}
        }
    }
    
    # This should not raise an error even if DeepSpeed is not available
    result = agent._initialize_deepspeed(mock_model, ds_config)
    assert result is not None
    assert len(result) == 4  # model, optimizer, _, scheduler
