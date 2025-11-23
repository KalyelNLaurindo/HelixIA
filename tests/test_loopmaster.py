import pytest
from agents.loopmaster import LoopmasterAgent, LoopConfig, PipelineStage, Decision, EvolutionCycle, StageResult

@pytest.fixture
def agent():
    return LoopmasterAgent()

@pytest.fixture
def config():
    return LoopConfig(
        max_cycles=5,
        auto_deploy=False,
        approval_threshold=0.8
    )

def test_loopmaster_initialization(agent):
    """Test Loopmaster initialization."""
    assert agent.state.current_stage == PipelineStage.IDLE
    assert agent.state.total_cycles_completed == 0
    assert agent.state.is_paused is False
    assert agent.state.is_stopped is False

def test_loop_config_defaults():
    """Test LoopConfig default values."""
    config = LoopConfig()
    assert config.max_cycles == 10
    assert config.auto_deploy is False
    assert config.approval_threshold == 0.8
    assert config.retry_on_failure is True

def test_start_cycle(agent):
    """Test starting a new evolution cycle."""
    cycle = agent.start_cycle()
    
    assert cycle.cycle_id == "cycle-0001"
    assert cycle.current_stage == PipelineStage.IDLE
    assert agent.state.active_cycle is not None

def test_cannot_start_multiple_cycles(agent):
    """Test that only one cycle can be active at a time."""
    agent.start_cycle()
    
    with pytest.raises(RuntimeError, match="already active"):
        agent.start_cycle()

def test_execute_pipeline(agent):
    """Test full pipeline execution."""
    cycle = agent.start_cycle()
    completed_cycle = agent.execute_pipeline()
    
    assert completed_cycle.completed_at is not None
    assert completed_cycle.final_verdict is not None
    assert len(completed_cycle.stage_results) == 5  # HUNTING, PROCESSING, FORGING, TRAINING, EVALUATING
    assert agent.state.total_cycles_completed == 1
    assert agent.state.active_cycle is None

def test_stage_execution_order(agent):
    """Test that stages execute in correct order."""
    cycle = agent.start_cycle()
    completed_cycle = agent.execute_pipeline()
    
    expected_order = [
        PipelineStage.HUNTING,
        PipelineStage.PROCESSING,
        PipelineStage.FORGING,
        PipelineStage.TRAINING,
        PipelineStage.EVALUATING
    ]
    
    actual_order = [r.stage for r in completed_cycle.stage_results]
    assert actual_order == expected_order

def test_decision_logic_approve(agent):
    """Test decision logic for approval."""
    cycle = agent.start_cycle()
    
    # Mock evaluation result with high score
    eval_result = StageResult(
        stage=PipelineStage.EVALUATING,
        status="success",
        artifacts={"overall_score": 0.9, "verdict": "APPROVED"}
    )
    cycle.stage_results.append(eval_result)
    
    decision = agent._execute_decision(cycle)
    assert decision == Decision.APPROVE
    assert cycle.current_stage == PipelineStage.APPROVED

def test_decision_logic_reject_low_score(agent):
    """Test decision logic for rejection due to low score."""
    cycle = agent.start_cycle()
    
    # Mock evaluation result with very low score
    eval_result = StageResult(
        stage=PipelineStage.EVALUATING,
        status="success",
        artifacts={"overall_score": 0.3, "verdict": "REJECTED"}
    )
    cycle.stage_results.append(eval_result)
    
    decision = agent._execute_decision(cycle)
    assert decision == Decision.GATHER_MORE_DATA

def test_decision_logic_retry(agent):
    """Test decision logic for retry."""
    cycle = agent.start_cycle()
    
    # Mock evaluation result with medium score
    eval_result = StageResult(
        stage=PipelineStage.EVALUATING,
        status="success",
        artifacts={"overall_score": 0.65, "verdict": "CONDITIONAL"}
    )
    cycle.stage_results.append(eval_result)
    
    decision = agent._execute_decision(cycle)
    assert decision == Decision.RETRY_TRAINING

def test_pause_resume(agent):
    """Test pause and resume functionality."""
    assert agent.state.is_paused is False
    
    agent.pause()
    assert agent.state.is_paused is True
    
    agent.resume()
    assert agent.state.is_paused is False

def test_cannot_start_cycle_when_paused(agent):
    """Test that cycles cannot start when paused."""
    agent.pause()
    
    with pytest.raises(RuntimeError, match="paused"):
        agent.start_cycle()

def test_stop_and_reset(agent):
    """Test stop and reset functionality."""
    agent.stop()
    assert agent.state.is_stopped is True
    
    with pytest.raises(RuntimeError, match="stopped"):
        agent.start_cycle()
    
    agent.reset()
    assert agent.state.is_stopped is False
    assert agent.state.current_stage == PipelineStage.IDLE

def test_cycle_history(agent):
    """Test cycle history tracking."""
    # Execute 3 cycles
    for i in range(3):
        cycle = agent.start_cycle()
        agent.execute_pipeline()
    
    history = agent.get_cycle_history()
    assert len(history) == 3
    assert history[0].cycle_id == "cycle-0001"
    assert history[2].cycle_id == "cycle-0003"

def test_get_system_state(agent):
    """Test getting system state."""
    state = agent.get_system_state()
    
    assert state.current_stage == PipelineStage.IDLE
    assert state.total_cycles_completed == 0
    assert state.active_cycle is None
