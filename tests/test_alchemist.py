import pytest
from agents.alchemist import AlchemistAgent, HunterArtifact, RefinedArtifact

@pytest.fixture
def agent():
    return AlchemistAgent()

@pytest.fixture
def sample_artifacts():
    return [
        HunterArtifact(
            source_url="http://example.com/1",
            content="This is a test document with some content about AI and machine learning."
        ),
        HunterArtifact(
            source_url="http://example.com/2",
            content="This is a test document with some content about AI and machine learning."  # Duplicate
        ),
        HunterArtifact(
            source_url="http://example.com/3",
            content="A completely different article about quantum computing and physics."
        )
    ]

def test_deduplication(agent, sample_artifacts):
    """Test that duplicate content is removed."""
    refined = agent.refine(sample_artifacts)
    assert len(refined) == 2  # Should remove 1 duplicate

def test_hash_content(agent):
    """Test that identical content produces the same hash."""
    text1 = "Hello World"
    text2 = "hello world"  # Different case
    text3 = "  Hello World  "  # Different whitespace
    
    hash1 = agent._hash_content(text1)
    hash2 = agent._hash_content(text2)
    hash3 = agent._hash_content(text3)
    
    assert hash1 == hash2 == hash3

def test_clean_text(agent):
    """Test text cleaning."""
    dirty_text = "Hello\x00World\n\n\n   Multiple   Spaces"
    cleaned = agent._clean_text(dirty_text)
    assert "\x00" not in cleaned
    assert "  " not in cleaned  # No double spaces
    assert cleaned == "HelloWorld Multiple Spaces"

def test_anonymization(agent):
    """Test PII anonymization."""
    text_with_pii = "Contact me at john.doe@example.com or call 555-123-4567"
    anonymized, was_modified = agent._anonymize(text_with_pii)
    
    # Should detect and anonymize email and phone
    assert was_modified is True
    assert "john.doe@example.com" not in anonymized or "555-123-4567" not in anonymized

def test_quality_scoring(agent):
    """Test quality scoring."""
    # Good quality text
    good_text = "This is a well-written document with multiple sentences. It contains diverse vocabulary and proper structure. The content is informative and well-organized."
    good_score = agent._score_quality(good_text)
    
    # Poor quality text (too short)
    poor_text = "Short"
    poor_score = agent._score_quality(poor_text)
    
    assert 0.0 <= good_score <= 1.0
    assert 0.0 <= poor_score <= 1.0
    assert good_score > poor_score

def test_refine_output_schema(agent, sample_artifacts):
    """Test that refined artifacts have the correct schema."""
    refined = agent.refine(sample_artifacts)
    
    for artifact in refined:
        assert isinstance(artifact, RefinedArtifact)
        assert hasattr(artifact, 'source_url')
        assert hasattr(artifact, 'content')
        assert hasattr(artifact, 'quality_score')
        assert hasattr(artifact, 'is_anonymized')
        assert hasattr(artifact, 'content_hash')
        assert 0.0 <= artifact.quality_score <= 1.0
