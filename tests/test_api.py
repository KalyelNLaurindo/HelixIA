import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "HelixIA API"
    assert data["status"] == "operational"

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data

def test_get_status():
    """Test system status endpoint."""
    response = client.get("/status")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "current_stage" in data
    assert "total_cycles_completed" in data

def test_pipeline_start():
    """Test pipeline start endpoint."""
    # Reset first
    client.post("/pipeline/reset")
    
    response = client.post("/pipeline/start")
    assert response.status_code == 200
    data = response.json()
    assert "cycle_id" in data
    assert "cycle-" in data["cycle_id"]

def test_pipeline_start_when_active():
    """Test that starting pipeline when active fails."""
    # Reset and start
    client.post("/pipeline/reset")
    client.post("/pipeline/start")
    
    # Try to start again
    response = client.post("/pipeline/start")
    assert response.status_code == 400

def test_pipeline_execute():
    """Test pipeline execution."""
    # Reset and start
    client.post("/pipeline/reset")
    client.post("/pipeline/start")
    
    response = client.post("/pipeline/execute")
    assert response.status_code == 200
    data = response.json()
    assert "verdict" in data

def test_pipeline_pause_resume():
    """Test pipeline pause and resume."""
    response = client.post("/pipeline/pause")
    assert response.status_code == 200
    assert response.json()["status"] == "paused"
    
    response = client.post("/pipeline/resume")
    assert response.status_code == 200
    assert response.json()["status"] == "running"

def test_pipeline_stop_reset():
    """Test pipeline stop and reset."""
    response = client.post("/pipeline/stop")
    assert response.status_code == 200
    assert response.json()["status"] == "stopped"
    
    response = client.post("/pipeline/reset")
    assert response.status_code == 200
    assert response.json()["status"] == "idle"

def test_get_pipeline_state():
    """Test getting pipeline state."""
    response = client.get("/pipeline/state")
    assert response.status_code == 200
    data = response.json()
    assert "current_stage" in data
    assert "total_cycles_completed" in data

def test_get_pipeline_history():
    """Test getting pipeline history."""
    response = client.get("/pipeline/history")
    assert response.status_code == 200
    data = response.json()
    assert "total_cycles" in data
    assert "cycles" in data

def test_list_models():
    """Test listing models."""
    response = client.get("/models")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_list_datasets():
    """Test listing datasets."""
    response = client.get("/datasets")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_agent_status_valid():
    """Test getting agent status for valid agent."""
    response = client.get("/agents/hunter/status")
    assert response.status_code == 200
    data = response.json()
    assert data["agent"] == "hunter"
    assert data["status"] == "operational"

def test_get_agent_status_invalid():
    """Test getting agent status for invalid agent."""
    response = client.get("/agents/invalid/status")
    assert response.status_code == 404
