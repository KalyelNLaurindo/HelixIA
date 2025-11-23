import logging
import json
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

# Configure logger
logger = logging.getLogger("LoopmasterAgent")
logging.basicConfig(level=logging.INFO)

# --- Enums ---

class PipelineStage(str, Enum):
    """Pipeline execution stages."""
    IDLE = "IDLE"
    HUNTING = "HUNTING"
    PROCESSING = "PROCESSING"
    FORGING = "FORGING"
    TRAINING = "TRAINING"
    EVALUATING = "EVALUATING"
    DECIDING = "DECIDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PAUSED = "PAUSED"
    STOPPED = "STOPPED"

class Decision(str, Enum):
    """Loopmaster decisions."""
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    RETRY_TRAINING = "RETRY_TRAINING"
    GATHER_MORE_DATA = "GATHER_MORE_DATA"

# --- Schemas ---

class StageResult(BaseModel):
    """Result from a pipeline stage."""
    stage: PipelineStage
    status: str  # success, failed, skipped
    artifacts: Dict[str, Any] = {}
    duration_seconds: float = 0.0
    error: Optional[str] = None

class EvolutionCycle(BaseModel):
    """Complete evolution cycle tracking."""
    cycle_id: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    current_stage: PipelineStage = PipelineStage.IDLE
    stage_results: List[StageResult] = []
    final_verdict: Optional[str] = None
    model_path: Optional[str] = None

class LoopConfig(BaseModel):
    """Loopmaster configuration."""
    max_cycles: int = 10
    auto_deploy: bool = False
    approval_threshold: float = 0.8
    retry_on_failure: bool = True
    data_path: str = "data/"
    output_path: str = "data/output/"

class SystemState(BaseModel):
    """Current system state."""
    current_stage: PipelineStage
    active_cycle: Optional[EvolutionCycle] = None
    total_cycles_completed: int = 0
    is_paused: bool = False
    is_stopped: bool = False

# --- Agent Logic ---

class LoopmasterAgent:
    """Pipeline orchestrator - the conductor of the HelixIA system."""
    
    # Stage transitions
    STAGE_FLOW = {
        PipelineStage.IDLE: PipelineStage.HUNTING,
        PipelineStage.HUNTING: PipelineStage.PROCESSING,
        PipelineStage.PROCESSING: PipelineStage.FORGING,
        PipelineStage.FORGING: PipelineStage.TRAINING,
        PipelineStage.TRAINING: PipelineStage.EVALUATING,
        PipelineStage.EVALUATING: PipelineStage.DECIDING,
    }
    
    def __init__(self, config: Optional[LoopConfig] = None):
        self.config = config or LoopConfig()
        self.state = SystemState(current_stage=PipelineStage.IDLE)
        self.cycle_history: List[EvolutionCycle] = []
        logger.info("LoopmasterAgent initialized")
    
    def start_cycle(self) -> EvolutionCycle:
        """
        Initiates a new evolution cycle.
        """
        if self.state.is_stopped:
            raise RuntimeError("System is stopped. Call reset() first.")
        
        if self.state.is_paused:
            raise RuntimeError("System is paused. Call resume() first.")
        
        if self.state.active_cycle:
            raise RuntimeError(f"Cycle {self.state.active_cycle.cycle_id} is already active")
        
        cycle_id = f"cycle-{len(self.cycle_history) + 1:04d}"
        cycle = EvolutionCycle(
            cycle_id=cycle_id,
            current_stage=PipelineStage.IDLE
        )
        
        self.state.active_cycle = cycle
        logger.info(f"Starting evolution cycle: {cycle_id}")
        
        return cycle
    
    def execute_pipeline(self) -> EvolutionCycle:
        """
        Executes the full pipeline for the active cycle.
        """
        if not self.state.active_cycle:
            raise RuntimeError("No active cycle. Call start_cycle() first.")
        
        cycle = self.state.active_cycle
        
        try:
            # Execute each stage sequentially
            self._execute_stage(PipelineStage.HUNTING, cycle)
            self._execute_stage(PipelineStage.PROCESSING, cycle)
            self._execute_stage(PipelineStage.FORGING, cycle)
            self._execute_stage(PipelineStage.TRAINING, cycle)
            self._execute_stage(PipelineStage.EVALUATING, cycle)
            
            # Make decision based on evaluation
            decision = self._execute_decision(cycle)
            
            # Finalize cycle
            cycle.completed_at = datetime.utcnow()
            cycle.final_verdict = decision.value
            
            self.cycle_history.append(cycle)
            self.state.total_cycles_completed += 1
            self.state.active_cycle = None
            self.state.current_stage = PipelineStage.IDLE
            
            logger.info(f"Cycle {cycle.cycle_id} completed with verdict: {decision.value}")
            
        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}")
            cycle.current_stage = PipelineStage.IDLE
            cycle.completed_at = datetime.utcnow()
            cycle.final_verdict = "FAILED"
            self.cycle_history.append(cycle)
            self.state.active_cycle = None
            raise
        
        return cycle
    
    def _execute_stage(self, stage: PipelineStage, cycle: EvolutionCycle):
        """Executes a single pipeline stage (mocked for MVP)."""
        logger.info(f"Executing stage: {stage.value}")
        
        cycle.current_stage = stage
        self.state.current_stage = stage
        start_time = datetime.utcnow()
        
        # Mock execution (in production, would call actual agents)
        result = StageResult(
            stage=stage,
            status="success",
            artifacts=self._mock_stage_artifacts(stage),
            duration_seconds=1.0
        )
        
        cycle.stage_results.append(result)
        logger.info(f"Stage {stage.value} completed successfully")
    
    def _mock_stage_artifacts(self, stage: PipelineStage) -> Dict[str, Any]:
        """Returns mock artifacts for each stage."""
        artifacts = {
            PipelineStage.HUNTING: {"urls_collected": 100, "data_size_mb": 50},
            PipelineStage.PROCESSING: {"cleaned_samples": 95, "quality_score": 0.85},
            PipelineStage.FORGING: {"model_config": "gpt-small", "training_config": "deepspeed-z2"},
            PipelineStage.TRAINING: {"checkpoint": "/models/model_v1", "final_loss": 0.45},
            PipelineStage.EVALUATING: {"overall_score": 0.82, "verdict": "APPROVED"}
        }
        return artifacts.get(stage, {})
    
    def _execute_decision(self, cycle: EvolutionCycle) -> Decision:
        """Makes decision based on evaluation results."""
        eval_result = next((r for r in cycle.stage_results if r.stage == PipelineStage.EVALUATING), None)
        
        if not eval_result:
            logger.warning("No evaluation result found, rejecting by default")
            return Decision.REJECT
        
        overall_score = eval_result.artifacts.get("overall_score", 0.0)
        verdict = eval_result.artifacts.get("verdict", "REJECTED")
        
        logger.info(f"Decision input: score={overall_score}, verdict={verdict}")
        
        if verdict == "APPROVED" and overall_score >= self.config.approval_threshold:
            cycle.current_stage = PipelineStage.APPROVED
            return Decision.APPROVE
        elif overall_score < 0.5:
            cycle.current_stage = PipelineStage.REJECTED
            return Decision.GATHER_MORE_DATA
        else:
            cycle.current_stage = PipelineStage.REJECTED
            return Decision.RETRY_TRAINING
    
    def get_system_state(self) -> SystemState:
        """Returns current system state."""
        return self.state
    
    def pause(self):
        """Pauses the pipeline execution."""
        self.state.is_paused = True
        logger.info("Pipeline paused")
    
    def resume(self):
        """Resumes the pipeline execution."""
        self.state.is_paused = False
        logger.info("Pipeline resumed")
    
    def stop(self):
        """Stops the pipeline and prevents new cycles."""
        self.state.is_stopped = True
        self.state.is_paused = False
        logger.info("Pipeline stopped")
    
    def reset(self):
        """Resets the system state."""
        self.state = SystemState(current_stage=PipelineStage.IDLE)
        logger.info("System reset")
    
    def get_cycle_history(self) -> List[EvolutionCycle]:
        """Returns all completed cycles."""
        return self.cycle_history

if __name__ == "__main__":
    # Simple test run
    loopmaster = LoopmasterAgent()
    
    print("Starting evolution cycle...")
    cycle = loopmaster.start_cycle()
    
    print(f"Executing pipeline for {cycle.cycle_id}...")
    completed_cycle = loopmaster.execute_pipeline()
    
    print(f"\nCycle completed!")
    print(f"  ID: {completed_cycle.cycle_id}")
    print(f"  Verdict: {completed_cycle.final_verdict}")
    print(f"  Stages executed: {len(completed_cycle.stage_results)}")
    
    state = loopmaster.get_system_state()
    print(f"\nSystem state:")
    print(f"  Current stage: {state.current_stage.value}")
    print(f"  Total cycles: {state.total_cycles_completed}")
