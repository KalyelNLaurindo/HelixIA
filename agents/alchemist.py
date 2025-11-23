import logging
import hashlib
import re
from typing import List, Set
from pydantic import BaseModel, Field
from datetime import datetime
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

# Configure logger
logger = logging.getLogger("AlchemistAgent")
logging.basicConfig(level=logging.INFO)

# --- Schemas ---

class HunterArtifact(BaseModel):
    """Input artifact from Hunter (reused for compatibility)."""
    source_url: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict = Field(default_factory=dict)
    quality_score: float = 0.0

class RefinedArtifact(BaseModel):
    """Output schema for refined data."""
    source_url: str
    content: str
    quality_score: float
    is_anonymized: bool = False
    content_hash: str
    metadata: dict = Field(default_factory=dict)

# --- Agent Logic ---

class AlchemistAgent:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
        self.seen_hashes: Set[str] = set()

    def refine(self, artifacts: List[HunterArtifact]) -> List[RefinedArtifact]:
        """
        Refines a list of artifacts by:
        1. Deduplicating
        2. Cleaning text
        3. Anonymizing PII
        4. Scoring quality
        """
        logger.info(f"Refining {len(artifacts)} artifacts")
        refined = []

        for artifact in artifacts:
            # 1. Clean text
            cleaned_text = self._clean_text(artifact.content)

            # 2. Deduplicate
            content_hash = self._hash_content(cleaned_text)
            if content_hash in self.seen_hashes:
                logger.debug(f"Skipping duplicate: {artifact.source_url}")
                continue
            self.seen_hashes.add(content_hash)

            # 3. Anonymize PII
            anonymized_text, is_anonymized = self._anonymize(cleaned_text)

            # 4. Score quality
            quality_score = self._score_quality(anonymized_text)

            refined.append(RefinedArtifact(
                source_url=artifact.source_url,
                content=anonymized_text,
                quality_score=quality_score,
                is_anonymized=is_anonymized,
                content_hash=content_hash,
                metadata={
                    "original_length": len(artifact.content),
                    "cleaned_length": len(cleaned_text),
                    "anonymized_length": len(anonymized_text)
                }
            ))

        logger.info(f"Refined to {len(refined)} unique artifacts")
        return refined

    def _clean_text(self, text: str) -> str:
        """Cleans text by normalizing whitespace and removing control characters."""
        # Remove control characters
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _hash_content(self, text: str) -> str:
        """Generates a SHA256 hash of normalized text for deduplication."""
        normalized = text.lower().strip()
        return hashlib.sha256(normalized.encode('utf-8')).hexdigest()

    def _anonymize(self, text: str) -> tuple[str, bool]:
        """
        Anonymizes PII using Presidio.
        Returns (anonymized_text, was_modified).
        """
        try:
            # Analyze for PII
            results = self.analyzer.analyze(text=text, language='en')
            
            if not results:
                return text, False

            # Anonymize detected entities
            anonymized_result = self.anonymizer.anonymize(
                text=text,
                analyzer_results=results
            )
            
            return anonymized_result.text, True
        except Exception as e:
            logger.warning(f"Anonymization failed: {e}")
            return text, False

    def _score_quality(self, text: str) -> float:
        """
        Scores text quality using heuristics.
        Returns a score in [0, 1].
        """
        score = 0.0
        
        # Length score (optimal range: 500-5000 chars)
        length = len(text)
        if length < 100:
            length_score = 0.0
        elif length < 500:
            length_score = length / 500
        elif length <= 5000:
            length_score = 1.0
        else:
            length_score = max(0.5, 1.0 - (length - 5000) / 10000)
        
        score += length_score * 0.4

        # Sentence structure score (presence of punctuation)
        sentences = text.count('.') + text.count('!') + text.count('?')
        if length > 0:
            sentence_density = sentences / (length / 100)  # sentences per 100 chars
            sentence_score = min(1.0, sentence_density / 2)  # optimal ~2 sentences per 100 chars
        else:
            sentence_score = 0.0
        
        score += sentence_score * 0.3

        # Word diversity score (unique words / total words)
        words = text.lower().split()
        if len(words) > 0:
            diversity = len(set(words)) / len(words)
            score += diversity * 0.3
        
        return min(1.0, max(0.0, score))

if __name__ == "__main__":
    # Simple test run
    agent = AlchemistAgent()
    
    test_artifacts = [
        HunterArtifact(
            source_url="http://example.com",
            content="This is a test document with some content. My email is john@example.com and phone is 555-1234."
        ),
        HunterArtifact(
            source_url="http://example.com/2",
            content="This is a test document with some content. My email is john@example.com and phone is 555-1234."  # Duplicate
        ),
        HunterArtifact(
            source_url="http://example.com/3",
            content="A different document with unique content about machine learning and AI systems."
        )
    ]
    
    refined = agent.refine(test_artifacts)
    print(f"Refined {len(refined)} artifacts from {len(test_artifacts)} inputs")
    for r in refined:
        print(f"- {r.source_url}: Quality={r.quality_score:.2f}, Anonymized={r.is_anonymized}")
