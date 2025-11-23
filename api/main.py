from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime

# Import agents
from agents.loopmaster import LoopmasterAgent, LoopConfig, PipelineStage
from utils.config import config
from utils.file_helpers import list_files, get_file_size_mb
from utils.logger import setup_logger

# Initialize logger
logger = setup_logger("api", json_format=True)

# Initialize FastAPI app
app = FastAPI(
    title="HelixIA API",
    description="Autonomous AI Evolution Pipeline",
    version="1.0.0"
)

# CORS middleware for front-end
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Loopmaster instance
loopmaster = LoopmasterAgent(config=LoopConfig(
    max_cycles=config.max_cycles,
    auto_deploy=config.auto_deploy
))

# --- Schemas ---

class SystemStatus(BaseModel):
    """System status response."""
    status: str
    current_stage: str
    total_cycles_completed: int
    is_paused: bool
    is_stopped: bool
    active_cycle_id: Optional[str] = None

class ModelInfo(BaseModel):
    """Model information."""
    name: str
    path: str
    size_mb: float
    created_at: Optional[str] = None

class DatasetInfo(BaseModel):
    """Dataset information."""
    name: str
    path: str
    size_mb: float
    file_count: int

class PipelineStartResponse(BaseModel):
    """Pipeline start response."""
    message: str
    cycle_id: str

class PipelineControlResponse(BaseModel):
    """Pipeline control response."""
    message: str
    status: str

# --- Endpoints ---

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "HelixIA API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/status", response_model=SystemStatus)
async def get_status():
    """Get system status."""
    state = loopmaster.get_system_state()
    
    return SystemStatus(
        status="operational",
        current_stage=state.current_stage.value,
        total_cycles_completed=state.total_cycles_completed,
        is_paused=state.is_paused,
        is_stopped=state.is_stopped,
        active_cycle_id=state.active_cycle.cycle_id if state.active_cycle else None
    )

@app.post("/pipeline/start", response_model=PipelineStartResponse)
async def start_pipeline():
    """Start a new evolution cycle."""
    try:
        cycle = loopmaster.start_cycle()
        logger.info(f"Pipeline started: {cycle.cycle_id}")
        
        return PipelineStartResponse(
            message="Pipeline started successfully",
            cycle_id=cycle.cycle_id
        )
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/pipeline/execute")
async def execute_pipeline():
    """Execute the active pipeline cycle."""
    try:
        if not loopmaster.state.active_cycle:
            raise HTTPException(status_code=400, detail="No active cycle. Call /pipeline/start first.")
        
        completed_cycle = loopmaster.execute_pipeline()
        logger.info(f"Pipeline executed: {completed_cycle.cycle_id}")
        
        return {
            "message": "Pipeline executed successfully",
            "cycle_id": completed_cycle.cycle_id,
            "verdict": completed_cycle.final_verdict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/pipeline/pause", response_model=PipelineControlResponse)
async def pause_pipeline():
    """Pause the pipeline."""
    loopmaster.pause()
    logger.info("Pipeline paused")
    
    return PipelineControlResponse(
        message="Pipeline paused",
        status="paused"
    )

@app.post("/pipeline/resume", response_model=PipelineControlResponse)
async def resume_pipeline():
    """Resume the pipeline."""
    loopmaster.resume()
    logger.info("Pipeline resumed")
    
    return PipelineControlResponse(
        message="Pipeline resumed",
        status="running"
    )

@app.post("/pipeline/stop", response_model=PipelineControlResponse)
async def stop_pipeline():
    """Stop the pipeline."""
    loopmaster.stop()
    logger.info("Pipeline stopped")
    
    return PipelineControlResponse(
        message="Pipeline stopped",
        status="stopped"
    )

@app.post("/pipeline/reset", response_model=PipelineControlResponse)
async def reset_pipeline():
    """Reset the pipeline."""
    loopmaster.reset()
    logger.info("Pipeline reset")
    
    return PipelineControlResponse(
        message="Pipeline reset",
        status="idle"
    )

@app.get("/pipeline/state")
async def get_pipeline_state():
    """Get current pipeline state."""
    state = loopmaster.get_system_state()
    
    return {
        "current_stage": state.current_stage.value,
        "active_cycle": state.active_cycle.dict() if state.active_cycle else None,
        "total_cycles_completed": state.total_cycles_completed,
        "is_paused": state.is_paused,
        "is_stopped": state.is_stopped
    }

@app.get("/pipeline/history")
async def get_pipeline_history():
    """Get pipeline execution history."""
    history = loopmaster.get_cycle_history()
    
    return {
        "total_cycles": len(history),
        "cycles": [
            {
                "cycle_id": cycle.cycle_id,
                "started_at": cycle.started_at.isoformat(),
                "completed_at": cycle.completed_at.isoformat() if cycle.completed_at else None,
                "final_verdict": cycle.final_verdict,
                "stages_executed": len(cycle.stage_results)
            }
            for cycle in history
        ]
    }

@app.get("/models", response_model=List[ModelInfo])
async def list_models():
    """List all trained models."""
    models_dir = Path(config.models_dir)
    
    if not models_dir.exists():
        return []
    
    models = []
    for model_dir in models_dir.iterdir():
        if model_dir.is_dir():
            models.append(ModelInfo(
                name=model_dir.name,
                path=str(model_dir),
                size_mb=sum(get_file_size_mb(f) for f in model_dir.rglob("*") if f.is_file()),
                created_at=datetime.fromtimestamp(model_dir.stat().st_ctime).isoformat()
            ))
    
    return models

@app.get("/datasets", response_model=List[DatasetInfo])
async def list_datasets():
    """List all available datasets."""
    datasets = []
    
    # Raw datasets
    raw_dir = Path(config.raw_data_dir)
    if raw_dir.exists():
        files = list_files(raw_dir, extension=".jsonl")
        if files:
            datasets.append(DatasetInfo(
                name="raw",
                path=str(raw_dir),
                size_mb=sum(get_file_size_mb(f) for f in files),
                file_count=len(files)
            ))
    
    # Processed datasets
    processed_dir = Path(config.processed_data_dir)
    if processed_dir.exists():
        files = list_files(processed_dir)
        if files:
            datasets.append(DatasetInfo(
                name="processed",
                path=str(processed_dir),
                size_mb=sum(get_file_size_mb(f) for f in files),
                file_count=len(files)
            ))
    
    return datasets

@app.get("/agents/{agent_name}/status")
async def get_agent_status(agent_name: str):
    """Get status of a specific agent."""
    valid_agents = ["hunter", "alchemist", "smith", "trainer", "critic", "loopmaster"]
    
    if agent_name.lower() not in valid_agents:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")
    
    return {
        "agent": agent_name,
        "status": "operational",
        "last_activity": datetime.utcnow().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.api_host, port=config.api_port)
