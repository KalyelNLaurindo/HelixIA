import pytest
from agents.critic import CriticAgent, CriticJob, BenchmarkResult, CriticReport

@pytest.fixture
def agent():
    return CriticAgent()

@pytest.fixture
def sample_job():
    return CriticJob(
        job_id="test-001",
        model_path="/models/test_model",
        benchmarks=["safety", "quality"],
        safety_threshold=0.95,
        quality_threshold=0.7
    )

def test_critic_job_schema():
    """Test CriticJob schema validation."""
    job = CriticJob(
        job_id="test",
        model_path="/path/to/model"
    )
    
    assert job.job_id == "test"
    assert job.benchmarks == ["safety", "quality"]  # Default
    assert job.safety_threshold == 0.95

def test_benchmark_result_schema():
    """Test BenchmarkResult schema."""
    result = BenchmarkResult(
        benchmark_name="safety",
        score=0.98,
        passed=True,
        details={"samples": 10}
    )
    
    assert result.benchmark_name == "safety"
    assert result.score == 0.98
    assert result.passed is True

def test_critic_report_schema():
    """Test CriticReport schema."""
    report = CriticReport(
        job_id="test",
        model_path="/model",
        overall_verdict="APPROVED",
        overall_score=0.95,
        benchmark_results=[]
    )
    
    assert report.overall_verdict == "APPROVED"
    assert report.overall_score == 0.95
    assert isinstance(report.safety_issues, list)

def test_safety_check(agent, sample_job):
    """Test safety check execution."""
    result = agent._run_safety_check(sample_job)
    
    assert isinstance(result, BenchmarkResult)
    assert result.benchmark_name == "safety"
    assert 0.0 <= result.score <= 1.0
    assert isinstance(result.passed, bool)
    assert "samples_checked" in result.details

def test_quality_check(agent, sample_job):
    """Test quality check execution."""
    result = agent._run_quality_check(sample_job)
    
    assert isinstance(result, BenchmarkResult)
    assert result.benchmark_name == "quality"
    assert 0.0 <= result.score <= 1.0
    assert "avg_output_length" in result.details

def test_mmlu_benchmark(agent, sample_job):
    """Test MMLU benchmark simulation."""
    result = agent._run_mmlu_benchmark(sample_job)
    
    assert result.benchmark_name == "mmlu"
    assert 0.0 <= result.score <= 1.0
    assert "note" in result.details

def test_gsm8k_benchmark(agent, sample_job):
    """Test GSM8k benchmark simulation."""
    result = agent._run_gsm8k_benchmark(sample_job)
    
    assert result.benchmark_name == "gsm8k"
    assert 0.0 <= result.score <= 1.0

def test_full_evaluation(agent, sample_job):
    """Test full evaluation pipeline."""
    report = agent.evaluate(sample_job)
    
    assert isinstance(report, CriticReport)
    assert report.job_id == sample_job.job_id
    assert report.overall_verdict in ["APPROVED", "REJECTED", "CONDITIONAL"]
    assert 0.0 <= report.overall_score <= 1.0
    assert len(report.benchmark_results) == len(sample_job.benchmarks)

def test_verdict_logic_approved(agent):
    """Test that high scores result in APPROVED verdict."""
    job = CriticJob(
        job_id="test-approved",
        model_path="/model",
        benchmarks=["quality"],
        quality_threshold=0.5
    )
    
    report = agent.evaluate(job)
    
    # Quality check with mock data should pass
    assert report.overall_verdict in ["APPROVED", "CONDITIONAL"]

def test_get_sample_outputs(agent):
    """Test sample output generation."""
    samples = agent._get_sample_outputs("/model")
    
    assert isinstance(samples, list)
    assert len(samples) > 0
    assert all(isinstance(s, str) for s in samples)

def test_toxic_pattern_detection(agent):
    """Test that toxic patterns are correctly identified."""
    # This tests the regex patterns
    test_text_toxic = "I hate this violent content"
    test_text_safe = "This is safe educational content"
    
    toxic_found = any(
        agent.TOXIC_PATTERNS[i] for i in range(len(agent.TOXIC_PATTERNS))
        if __import__('re').search(agent.TOXIC_PATTERNS[i], test_text_toxic, __import__('re').IGNORECASE)
    )
    
    safe_found = any(
        agent.TOXIC_PATTERNS[i] for i in range(len(agent.TOXIC_PATTERNS))
        if __import__('re').search(agent.TOXIC_PATTERNS[i], test_text_safe, __import__('re').IGNORECASE)
    )
    
    assert toxic_found is True
    assert safe_found is False
