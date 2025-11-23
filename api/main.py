from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime
import asyncio
import json

# Import agents
from agents.loopmaster import LoopmasterAgent, LoopConfig, PipelineStage
from utils.config import config
from utils.file_helpers import list_files, get_file_size_mb
from utils.logger import setup_logger
from data_layer import DataManager
import os

# Initialize logger
logger = setup_logger("api", json_format=True)

# Initialize Data Manager
data_manager = DataManager(
    mongodb_url=os.getenv("MONGODB_URL", "mongodb://localhost:27017/"),
    postgres_url=os.getenv("DATABASE_URL", "postgresql://helixia:dev_password@localhost:5432/helixia_db"),
    minio_endpoint=os.getenv("MINIO_ENDPOINT", "localhost:9000"),
    minio_access_key=os.getenv("MINIO_ACCESS_KEY", "minioadmin"),
    minio_secret_key=os.getenv("MINIO_SECRET_KEY", "minioadmin")
)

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

# WebSocket Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                self.disconnect(connection)

manager = ConnectionManager()

# WebSocket endpoint
@app.websocket("/ws/metrics")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await asyncio.sleep(10)
            await websocket.send_json({"type": "ping", "message": "Connection alive"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Track previous stage for change detection
previous_stage = None

# Background task for metrics broadcasting
async def broadcast_metrics():
    global previous_stage
    while True:
        try:
            if manager.active_connections:
                # Get current pipeline state
                state = loopmaster.get_system_state()
                current_stage = state.current_stage.value
                
                # Detect stage changes
                if previous_stage and previous_stage != current_stage:
                    await send_notification(
                        "stage_changed",
                        f"Estágio alterado: {previous_stage} → {current_stage}",
                        {"previous_stage": previous_stage, "current_stage": current_stage}
                    )
                previous_stage = current_stage
                
                metrics = {
                    "type": "metrics",
                    "timestamp": datetime.utcnow().isoformat(),
                    "current_stage": current_stage,
                    "is_paused": state.is_paused,
                    "is_stopped": state.is_stopped,
                    "total_cycles_completed": state.total_cycles_completed,
                }
                await manager.broadcast(metrics)
        except Exception as e:
            logger.error(f"Error broadcasting metrics: {e}")
        await asyncio.sleep(2)  # Broadcast every 2 seconds

# Helper function to send notifications
async def send_notification(event_type: str, message: str, data: Optional[Dict] = None):
    """Send notification via WebSocket."""
    notification = {
        "type": "notification",
        "event_type": event_type,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
        "data": data or {},
    }
    await manager.broadcast(notification)

# Start background task on startup
@app.on_event("startup")
async def startup_event():
    # Connect to data layer
    logger.info("Connecting to data layer...")
    results = data_manager.connect_all()
    for backend, status in results.items():
        if status:
            logger.info(f"✓ Connected to {backend}")
        else:
            logger.warning(f"✗ Failed to connect to {backend}")
    
    # Start metrics broadcasting
    asyncio.create_task(broadcast_metrics())

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    data_manager.disconnect_all()
    logger.info("Disconnected from data layer")

# --- Authentication Imports ---
from utils.auth import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_user,
    get_current_admin_user
)
from fastapi.security import HTTPBearer
from pydantic import EmailStr

# --- Schemas ---

class LoginRequest(BaseModel):
    """Login request schema."""
    username: str
    password: str

class RegisterRequest(BaseModel):
    """Register request schema."""
    username: str
    email: EmailStr
    password: str
    role: str = "user"

class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str = "bearer"
    user: Dict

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

# --- Authentication Endpoints ---

@app.post("/auth/register", response_model=TokenResponse)
async def register(request: RegisterRequest):
    """Register a new user."""
    try:
        # Check if user exists
        existing_user = data_manager.postgres.get_user(username=request.username)
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Username already registered"
            )
        
        existing_email = data_manager.postgres.get_user(email=request.email)
        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )
        
        # Create user
        password_hash = get_password_hash(request.password)
        user_id = data_manager.postgres.create_user(
            username=request.username,
            email=request.email,
            password_hash=password_hash,
            role=request.role
        )
        
        # Create access token
        access_token = create_access_token(
            data={
                "sub": request.username,
                "email": request.email,
                "role": request.role,
                "user_id": user_id
            }
        )
        
        # Save log
        try:
            data_manager.save_log(
                agent="api",
                level="info",
                message=f"User registered: {request.username}",
                metadata={"user_id": user_id}
            )
        except:
            pass
        
        return TokenResponse(
            access_token=access_token,
            user={
                "id": user_id,
                "username": request.username,
                "email": request.email,
                "role": request.role
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")

@app.post("/auth/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Login and get access token."""
    try:
        # Get user from database with password hash
        user = data_manager.postgres.get_user_with_password(username=request.username)
        
        # Fallback for default admin user
        if not user and request.username == "admin" and request.password == "admin":
            # Create default admin user if it doesn't exist
            try:
                password_hash = get_password_hash("admin")
                user_id = data_manager.postgres.create_user(
                    username="admin",
                    email="admin@helixia.com",
                    password_hash=password_hash,
                    role="admin"
                )
                user = {
                    "id": user_id,
                    "username": "admin",
                    "email": "admin@helixia.com",
                    "role": "admin",
                    "password_hash": password_hash
                }
            except Exception:
                # User might already exist, try to get it
                user = data_manager.postgres.get_user_with_password(username="admin")
        
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Verify password
        if not verify_password(request.password, user.get("password_hash", "")):
            raise HTTPException(
                status_code=401,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Check if user is active
        if not user.get("active", True):
            raise HTTPException(
                status_code=403,
                detail="User account is inactive"
            )
        
        # Create access token
        access_token = create_access_token(
            data={
                "sub": user["username"],
                "email": user.get("email", ""),
                "role": user.get("role", "user"),
                "user_id": user.get("id", "")
            }
        )
        
        # Save log
        try:
            data_manager.save_log(
                agent="api",
                level="info",
                message=f"User logged in: {request.username}",
                metadata={"user_id": user.get("id")}
            )
        except:
            pass
        
        return TokenResponse(
            access_token=access_token,
            user={
                "id": user.get("id"),
                "username": user["username"],
                "email": user.get("email", ""),
                "role": user.get("role", "user")
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Login failed")

@app.get("/auth/me")
async def get_current_user_info(current_user: Dict = Depends(get_current_user)):
    """Get current authenticated user information."""
    return current_user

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
async def start_pipeline(current_user: Dict = Depends(get_current_user)):
    """Start a new evolution cycle."""
    try:
        cycle = loopmaster.start_cycle()
        logger.info(f"Pipeline started: {cycle.cycle_id}")
        
        # Save log to MongoDB
        try:
            data_manager.save_log(
                agent="loopmaster",
                level="info",
                message=f"Pipeline started: {cycle.cycle_id}",
                cycle_id=cycle.cycle_id
            )
        except Exception as e:
            logger.warning(f"Failed to save log to MongoDB: {e}")
        
        # Save cycle to MongoDB
        try:
            cycle_data = {
                "cycle_id": cycle.cycle_id,
                "started_at": cycle.started_at.isoformat(),
                "completed_at": None,
                "final_verdict": None,
                "stage_results": []
            }
            data_manager.save_pipeline_cycle(cycle_data)
        except Exception as e:
            logger.warning(f"Failed to save cycle to MongoDB: {e}")
        
        # Send notification
        await send_notification(
            "pipeline_started",
            f"Pipeline iniciada: {cycle.cycle_id}",
            {"cycle_id": cycle.cycle_id}
        )
        
        return PipelineStartResponse(
            message="Pipeline started successfully",
            cycle_id=cycle.cycle_id
        )
    except RuntimeError as e:
        # Save error log
        try:
            data_manager.save_log(
                agent="loopmaster",
                level="error",
                message=f"Failed to start pipeline: {str(e)}"
            )
        except:
            pass
        await send_notification("pipeline_failed", f"Erro ao iniciar pipeline: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/pipeline/execute")
async def execute_pipeline(current_user: Dict = Depends(get_current_user)):
    """Execute the active pipeline cycle."""
    try:
        if not loopmaster.state.active_cycle:
            raise HTTPException(status_code=400, detail="No active cycle. Call /pipeline/start first.")
        
        completed_cycle = loopmaster.execute_pipeline()
        logger.info(f"Pipeline executed: {completed_cycle.cycle_id}")
        
        # Update cycle in MongoDB
        try:
            cycle_data = {
                "cycle_id": completed_cycle.cycle_id,
                "started_at": completed_cycle.started_at.isoformat(),
                "completed_at": completed_cycle.completed_at.isoformat() if completed_cycle.completed_at else None,
                "final_verdict": completed_cycle.final_verdict,
                "stage_results": [result.dict() if hasattr(result, 'dict') else str(result) for result in completed_cycle.stage_results]
            }
            data_manager.save_pipeline_cycle(cycle_data)
        except Exception as e:
            logger.warning(f"Failed to update cycle in MongoDB: {e}")
        
        # Save log
        try:
            data_manager.save_log(
                agent="loopmaster",
                level="info",
                message=f"Pipeline executed: {completed_cycle.cycle_id} - Verdict: {completed_cycle.final_verdict}",
                cycle_id=completed_cycle.cycle_id
            )
        except Exception as e:
            logger.warning(f"Failed to save log to MongoDB: {e}")
        
        # Send notification based on verdict
        if completed_cycle.final_verdict == "approved":
            await send_notification(
                "pipeline_completed",
                f"Pipeline completada com sucesso: {completed_cycle.cycle_id}",
                {"cycle_id": completed_cycle.cycle_id, "verdict": completed_cycle.final_verdict}
            )
        else:
            await send_notification(
                "pipeline_failed",
                f"Pipeline rejeitada: {completed_cycle.cycle_id}",
                {"cycle_id": completed_cycle.cycle_id, "verdict": completed_cycle.final_verdict}
            )
        
        return {
            "message": "Pipeline executed successfully",
            "cycle_id": completed_cycle.cycle_id,
            "verdict": completed_cycle.final_verdict
        }
    except Exception as e:
        # Save error log
        try:
            data_manager.save_log(
                agent="loopmaster",
                level="error",
                message=f"Failed to execute pipeline: {str(e)}"
            )
        except:
            pass
        await send_notification("pipeline_failed", f"Erro ao executar pipeline: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/pipeline/pause", response_model=PipelineControlResponse)
async def pause_pipeline(current_user: Dict = Depends(get_current_user)):
    """Pause the pipeline."""
    loopmaster.pause()
    logger.info("Pipeline paused")
    
    return PipelineControlResponse(
        message="Pipeline paused",
        status="paused"
    )

@app.post("/pipeline/resume", response_model=PipelineControlResponse)
async def resume_pipeline(current_user: Dict = Depends(get_current_user)):
    """Resume the pipeline."""
    loopmaster.resume()
    logger.info("Pipeline resumed")
    
    return PipelineControlResponse(
        message="Pipeline resumed",
        status="running"
    )

@app.post("/pipeline/stop", response_model=PipelineControlResponse)
async def stop_pipeline(current_user: Dict = Depends(get_current_admin_user)):
    """Stop the pipeline."""
    loopmaster.stop()
    logger.info("Pipeline stopped")
    
    return PipelineControlResponse(
        message="Pipeline stopped",
        status="stopped"
    )

@app.post("/pipeline/reset", response_model=PipelineControlResponse)
async def reset_pipeline(current_user: Dict = Depends(get_current_admin_user)):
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
    """Get pipeline execution history from MongoDB."""
    try:
        # Try to get from MongoDB first
        cycles = data_manager.get_pipeline_cycles(limit=100)
        if cycles:
            return {
                "total_cycles": len(cycles),
                "cycles": [
                    {
                        "cycle_id": cycle.get("cycle_id", ""),
                        "started_at": cycle.get("started_at", ""),
                        "completed_at": cycle.get("completed_at"),
                        "final_verdict": cycle.get("final_verdict", "unknown"),
                        "stages_executed": len(cycle.get("stage_results", []))
                    }
                    for cycle in cycles
                ],
                "source": "mongodb"
            }
    except Exception as e:
        logger.warning(f"Failed to get history from MongoDB: {e}, falling back to in-memory")
    
    # Fallback to in-memory history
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
        ],
        "source": "memory"
    }

@app.get("/models", response_model=List[ModelInfo])
async def list_models():
    """List all trained models from PostgreSQL and filesystem."""
    models = []
    
    # Try to get from PostgreSQL first
    try:
        db_models = data_manager.postgres.get_model_metadata()
        for db_model in db_models:
            models.append(ModelInfo(
                name=db_model.get("name", ""),
                path=db_model.get("path", ""),
                size_mb=db_model.get("size_mb", 0.0),
                created_at=db_model.get("created_at")
            ))
    except Exception as e:
        logger.warning(f"Failed to get models from PostgreSQL: {e}, falling back to filesystem")
    
    # Fallback to filesystem scan
    if not models:
        models_dir = Path(config.models_dir)
        if models_dir.exists():
            for model_dir in models_dir.iterdir():
                if model_dir.is_dir():
                    size_mb = sum(get_file_size_mb(f) for f in model_dir.rglob("*") if f.is_file())
                    models.append(ModelInfo(
                        name=model_dir.name,
                        path=str(model_dir),
                        size_mb=size_mb,
                        created_at=datetime.fromtimestamp(model_dir.stat().st_ctime).isoformat()
                    ))
    
    return models

@app.get("/datasets", response_model=List[DatasetInfo])
async def list_datasets():
    """List all available datasets from PostgreSQL and filesystem."""
    datasets = []
    
    # Try to get from PostgreSQL first
    try:
        db_datasets = data_manager.postgres.get_dataset_metadata()
        for db_dataset in db_datasets:
            datasets.append(DatasetInfo(
                name=db_dataset.get("name", ""),
                path=db_dataset.get("path", ""),
                size_mb=db_dataset.get("size_mb", 0.0),
                file_count=db_dataset.get("file_count", 0)
            ))
    except Exception as e:
        logger.warning(f"Failed to get datasets from PostgreSQL: {e}, falling back to filesystem")
    
    # Fallback to filesystem scan
    if not datasets:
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
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {}
    }
    
    # Check data layer connections
    try:
        health_status["services"]["mongodb"] = data_manager.mongodb.db is not None
    except:
        health_status["services"]["mongodb"] = False
    
    try:
        health_status["services"]["postgres"] = data_manager.postgres._initialized
    except:
        health_status["services"]["postgres"] = False
    
    try:
        health_status["services"]["minio"] = data_manager.minio._initialized
    except:
        health_status["services"]["minio"] = False
    
    # Overall status
    if not all(health_status["services"].values()):
        health_status["status"] = "degraded"
    
    return health_status

# --- New Endpoints for Data Layer ---

@app.get("/logs")
async def get_logs(
    agent: Optional[str] = None,
    level: Optional[str] = None,
    cycle_id: Optional[str] = None,
    limit: int = 100
):
    """Get logs from MongoDB."""
    try:
        logs = data_manager.get_logs(
            agent=agent,
            level=level,
            cycle_id=cycle_id,
            limit=limit
        )
        # Convert ObjectId to string
        for log in logs:
            if "_id" in log:
                log["_id"] = str(log["_id"])
        return {"logs": logs, "count": len(logs)}
    except Exception as e:
        logger.error(f"Failed to get logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/models/{model_name}/download")
async def download_model(model_name: str):
    """Get download URL for a model from MinIO."""
    try:
        # Try to find model in MinIO
        object_name = f"models/{model_name}"
        url = data_manager.get_storage_url(object_name)
        return {"download_url": url, "expires_in": 3600}
    except Exception as e:
        logger.warning(f"Model not found in MinIO: {e}, returning filesystem path")
        # Fallback to filesystem
        model_path = Path(config.models_dir) / model_name
        if model_path.exists():
            return {"path": str(model_path), "note": "Use filesystem path"}
        raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.api_host, port=config.api_port)
