import pytest
from agents.hunter import HunterAgent, HunterJob
from unittest.mock import MagicMock, patch

@pytest.fixture
def agent():
    return HunterAgent()

def test_robots_txt_allowed(agent):
    """Test robots.txt allowance."""
    with patch("urllib.robotparser.RobotFileParser.can_fetch", return_value=True):
        with patch("urllib.robotparser.RobotFileParser.read"):
            assert agent._check_robots_txt("http://example.com/allowed") is True

def test_robots_txt_disallowed(agent):
    """Test robots.txt disallowance."""
    with patch("urllib.robotparser.RobotFileParser.can_fetch", return_value=False):
        with patch("urllib.robotparser.RobotFileParser.read"):
            assert agent._check_robots_txt("http://example.com/forbidden") is False

def test_extract_links(agent):
    """Test link extraction from HTML."""
    html_content = '<html><body><a href="/page2">Link</a><a href="http://external.com">External</a></body></html>'
    links = agent._extract_links(html_content, "http://example.com")
    assert "http://example.com/page2" in links
    assert "http://external.com" in links

@patch('agents.hunter.trafilatura.fetch_url')
@patch('agents.hunter.trafilatura.extract')
def test_recursive_crawl(mock_extract, mock_fetch, agent):
    """Test that the crawler respects depth and follows links."""
    # Mock fetch to return different content based on URL
    def side_effect(url):
        if url == "http://start.com":
            return '<html><a href="http://start.com/page2">Next</a></html>'
        elif url == "http://start.com/page2":
            return '<html>Content 2</html>'
        return None
    
    mock_fetch.side_effect = side_effect
    mock_extract.return_value = "Valid content length " * 10 # Make it pass filter

    # Mock robots.txt to allow everything
    with patch.object(agent, '_check_robots_txt', return_value=True):
        job = HunterJob(
            job_id="test-recursive",
            keywords=[],
            urls=["http://start.com"],
            max_depth=1,
            max_pages=5
        )
        results = agent.hunt(job)
        
        # Should collect start.com and start.com/page2
        assert len(results) == 2
        urls = [r.source_url for r in results]
        assert "http://start.com" in urls
        assert "http://start.com/page2" in urls

def test_keyword_search_structure(agent):
    """Test that keyword search returns a list (even if empty mock)."""
    results = agent._search_keywords(["test"])
    assert isinstance(results, list)
