import logging
import json
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer, get_scheduler
from torch.utils.data import DataLoader, Dataset

try:
    import deepspeed
    DEEPSPEED_AVAILABLE = True
except ImportError:
    DEEPSPEED_AVAILABLE = False
    logger = logging.getLogger("TrainerAgent")
    logger.warning("DeepSpeed not available. Training will use standard PyTorch.")

# Configure logger
logger = logging.getLogger("TrainerAgent")
logging.basicConfig(level=logging.INFO)

# --- Schemas ---

class TrainingJob(BaseModel):
    """Input schema for a training job."""
    job_id: str
    architecture_config: Dict[str, Any]  # Renamed from model_config to avoid Pydantic v2 conflict
    deepspeed_config: Dict[str, Any]
    dataset_path: str
    output_dir: str
    max_steps: int = 1000
    eval_interval: int = 100
    save_interval: int = 500
    resume_from_checkpoint: Optional[str] = None

class TrainingResult(BaseModel):
    """Output schema for training results."""
    job_id: str
    checkpoint_path: str
    final_loss: float
    total_steps: int
    training_time_seconds: float
    metrics: Dict[str, Any] = {}

# --- Simple Dataset (for testing) ---

class SimpleTextDataset(Dataset):
    """Simple dataset for causal language modeling."""
    def __init__(self, data_path: str, tokenizer, max_length: int = 512):
        self.tokenizer = tokenizer
        self.max_length = max_length
        
        # For MVP, assume data is a text file with one sample per line
        with open(data_path, 'r', encoding='utf-8') as f:
            self.texts = [line.strip() for line in f if line.strip()]
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = self.texts[idx]
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            truncation=True,
            padding='max_length',
            return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].squeeze()
        attention_mask = encoding['attention_mask'].squeeze()
        
        # For causal LM, labels are the same as input_ids
        labels = input_ids.clone()
        labels[attention_mask == 0] = -100  # Ignore padding in loss
        
        return {
            'input_ids': input_ids,
            'attention_mask': attention_mask,
            'labels': labels
        }

# --- Agent Logic ---

class TrainerAgent:
    """Distributed training orchestrator using DeepSpeed."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"TrainerAgent initialized on device: {self.device}")
    
    def train(self, job: TrainingJob) -> TrainingResult:
        """
        Executes a training job with DeepSpeed.
        """
        logger.info(f"Starting training job {job.job_id}")
        start_time = datetime.now()
        
        # 1. Initialize model
        model, tokenizer = self._initialize_model(job.architecture_config)
        
        # 2. Initialize dataset
        dataset = SimpleTextDataset(job.dataset_path, tokenizer)
        dataloader = DataLoader(
            dataset,
            batch_size=job.deepspeed_config.get('train_micro_batch_size_per_gpu', 1),
            shuffle=True
        )
        
        # 3. Initialize DeepSpeed
        model_engine, optimizer, _, lr_scheduler = self._initialize_deepspeed(
            model, job.deepspeed_config
        )
        
        # 4. Resume from checkpoint if specified
        start_step = 0
        if job.resume_from_checkpoint:
            start_step = self._load_checkpoint(model_engine, job.resume_from_checkpoint)
        
        # 5. Training loop
        metrics = self._train_loop(
            model_engine=model_engine,
            dataloader=dataloader,
            job=job,
            start_step=start_step
        )
        
        # 6. Save final checkpoint
        final_checkpoint = self._save_checkpoint(
            model_engine, 
            job.output_dir, 
            job.max_steps,
            metrics
        )
        
        training_time = (datetime.now() - start_time).total_seconds()
        
        return TrainingResult(
            job_id=job.job_id,
            checkpoint_path=final_checkpoint,
            final_loss=metrics.get('loss', 0.0),
            total_steps=job.max_steps,
            training_time_seconds=training_time,
            metrics=metrics
        )
    
    def _initialize_model(self, config: Dict[str, Any]):
        """Initializes model from architecture config."""
        # For MVP, we'll use a pretrained model as base
        # In production, this would build from scratch using config
        model_name = config.get('pretrained_model', 'gpt2')
        
        logger.info(f"Loading model: {model_name}")
        model = AutoModelForCausalLM.from_pretrained(model_name)
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        return model, tokenizer
    
    def _initialize_deepspeed(self, model, ds_config: Dict[str, Any]):
        """Initializes DeepSpeed engine."""
        if not DEEPSPEED_AVAILABLE:
            logger.warning("DeepSpeed not available, using standard PyTorch optimizer")
            # Fallback to standard PyTorch
            optimizer = torch.optim.AdamW(
                model.parameters(),
                lr=ds_config.get('optimizer', {}).get('params', {}).get('lr', 1e-4)
            )
            model = model.to(self.device)
            return model, optimizer, None, None
        
        # DeepSpeed expects optimizer in config or as parameter
        # For simplicity, we'll let DeepSpeed create it from config
        
        model_engine, optimizer, _, lr_scheduler = deepspeed.initialize(
            model=model,
            config=ds_config
        )
        
        logger.info(f"DeepSpeed initialized with ZeRO stage {ds_config.get('zero_optimization', {}).get('stage', 0)}")
        return model_engine, optimizer, None, lr_scheduler
    
    def _train_loop(self, model_engine, dataloader, job: TrainingJob, start_step: int = 0):
        """Main training loop."""
        model_engine.train()
        total_loss = 0.0
        step = start_step
        
        while step < job.max_steps:
            for batch in dataloader:
                if step >= job.max_steps:
                    break
                
                # Move batch to device
                batch = {k: v.to(model_engine.device) for k, v in batch.items()}
                
                # Forward pass
                outputs = model_engine(
                    input_ids=batch['input_ids'],
                    attention_mask=batch['attention_mask'],
                    labels=batch['labels']
                )
                
                loss = outputs.loss
                
                # Backward pass
                model_engine.backward(loss)
                model_engine.step()
                
                total_loss += loss.item()
                step += 1
                
                # Logging
                if step % 10 == 0:
                    avg_loss = total_loss / step
                    logger.info(f"Step {step}/{job.max_steps} | Loss: {loss.item():.4f} | Avg Loss: {avg_loss:.4f}")
                
                # Save checkpoint
                if step % job.save_interval == 0:
                    self._save_checkpoint(model_engine, job.output_dir, step, {'loss': loss.item()})
        
        avg_loss = total_loss / max(step, 1)
        return {'loss': avg_loss, 'steps': step}
    
    def _save_checkpoint(self, model_engine, output_dir: str, step: int, metrics: Dict[str, Any]) -> str:
        """Saves checkpoint using DeepSpeed."""
        checkpoint_dir = Path(output_dir) / f"checkpoint-{step}"
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # DeepSpeed saves model, optimizer, and scheduler
        model_engine.save_checkpoint(str(checkpoint_dir))
        
        # Save metrics separately
        metrics_path = checkpoint_dir / "metrics.json"
        with open(metrics_path, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        logger.info(f"Checkpoint saved to {checkpoint_dir}")
        return str(checkpoint_dir)
    
    def _load_checkpoint(self, model_engine, checkpoint_path: str) -> int:
        """Loads checkpoint using DeepSpeed."""
        logger.info(f"Loading checkpoint from {checkpoint_path}")
        
        _, client_state = model_engine.load_checkpoint(checkpoint_path)
        
        # Extract step from checkpoint name
        step = int(Path(checkpoint_path).name.split('-')[-1])
        logger.info(f"Resumed from step {step}")
        return step

if __name__ == "__main__":
    # Simple test run
    agent = TrainerAgent()
    
    # Mock job (would come from Smith in production)
    job = TrainingJob(
        job_id="test-training-001",
        architecture_config={
            "pretrained_model": "gpt2"
        },
        deepspeed_config={
            "train_batch_size": 8,
            "train_micro_batch_size_per_gpu": 2,
            "gradient_accumulation_steps": 4,
            "optimizer": {
                "type": "AdamW",
                "params": {
                    "lr": 3e-5,
                    "betas": [0.9, 0.999],
                    "eps": 1e-8,
                    "weight_decay": 0.01
                }
            },
            "zero_optimization": {
                "stage": 2
            }
        },
        dataset_path="data/train.txt",
        output_dir="checkpoints/test",
        max_steps=100,
        save_interval=50
    )
    
    print("Note: This is a mock run. Real training requires a dataset at data/train.txt")
