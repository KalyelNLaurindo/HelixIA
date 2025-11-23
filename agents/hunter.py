import logging
from typing import List, Optional, Set, Deque
from collections import deque
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
from pydantic import BaseModel, Field, HttpUrl
import trafilatura
import requests
from datetime import datetime
from lxml import html

# Configure logger
logger = logging.getLogger("HunterAgent")
logging.basicConfig(level=logging.INFO)

# --- Schemas ---

class HunterJob(BaseModel):
    """Input schema for a hunting job."""
    job_id: str = Field(..., description="Unique identifier for the job")
    keywords: List[str] = Field(..., description="List of keywords to search for")
    urls: List[HttpUrl] = Field(default=[], description="Specific URLs to crawl")
    max_depth: int = Field(default=1, description="Maximum crawl depth")
    max_pages: int = Field(default=10, description="Maximum number of pages to fetch")

class HunterArtifact(BaseModel):
    """Output schema for a collected artifact."""
    source_url: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict = Field(default_factory=dict)
    quality_score: float = 0.0

# --- Agent Logic ---

class HunterAgent:
    def __init__(self):
        self.session = requests.Session()
        self.user_agent = "HelixIA/1.0 (Research Bot; +http://helixia.ai)"
        self.session.headers.update({
            "User-Agent": self.user_agent
        })
        self.robots_cache = {}

    def hunt(self, job: HunterJob) -> List[HunterArtifact]:
        """
        Executes a hunting job with recursive crawling and keyword search.
        """
        logger.info(f"Starting job {job.job_id}")
        artifacts = []
        visited: Set[str] = set()
        queue: Deque[tuple[str, int]] = deque()

        # 1. Seed from Keywords
        keyword_seeds = self._search_keywords(job.keywords)
        for url in keyword_seeds:
            queue.append((url, 0))

        # 2. Seed from Job URLs
        for url in job.urls:
            queue.append((str(url), 0))

        # 3. BFS Crawl
        while queue and len(artifacts) < job.max_pages:
            url, depth = queue.popleft()
            
            if url in visited:
                continue
            visited.add(url)

            if depth > job.max_depth:
                continue

            if not self._check_robots_txt(url):
                logger.info(f"Skipping {url} due to robots.txt")
                continue

            print(f"DEBUG: Processing {url}, Depth: {depth}") # DEBUG

            try:
                # Fetch & Extract
                downloaded = trafilatura.fetch_url(url)
                print(f"DEBUG: Downloaded: {bool(downloaded)}") # DEBUG
                if not downloaded:
                    continue

                # Extract Text
                text = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
                print(f"DEBUG: Extracted text length: {len(text) if text else 0}") # DEBUG
                if text and self._pass_filters(text):
                    print(f"DEBUG: Text passed filters") # DEBUG
                    artifacts.append(HunterArtifact(
                        source_url=url,
                        content=text,
                        metadata={"length": len(text), "depth": depth}
                    ))
                else:
                    print(f"DEBUG: Text failed filters") # DEBUG

                # Extract Links for Recursion
                if depth < job.max_depth:
                    links = self._extract_links(downloaded, url)
                    print(f"DEBUG: Extracted links: {links}") # DEBUG
                    for link in links:
                        if link not in visited:
                            queue.append((link, depth + 1))

            except Exception as e:
                logger.error(f"Failed to process {url}: {e}")

        logger.info(f"Job {job.job_id} complete. Collected {len(artifacts)} artifacts.")
        return artifacts

    def _search_keywords(self, keywords: List[str]) -> List[str]:
        """
        Generates seed URLs from keywords.
        TODO: Integrate with real search API (Serper, Bing).
        """
        logger.info(f"Searching for keywords: {keywords}")
        # Mock implementation
        return []

    def _check_robots_txt(self, url: str) -> bool:
        """Checks if crawling is allowed by robots.txt."""
        parsed = urlparse(url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        robots_url = urljoin(base_url, "/robots.txt")

        if base_url not in self.robots_cache:
            rp = RobotFileParser()
            rp.set_url(robots_url)
            try:
                rp.read()
                self.robots_cache[base_url] = rp
            except Exception:
                # If robots.txt fails, assume allowed (standard permissive behavior)
                # or disallowed depending on policy. We'll be permissive but log it.
                logger.warning(f"Could not fetch robots.txt for {base_url}, assuming allowed.")
                self.robots_cache[base_url] = None

        rp = self.robots_cache[base_url]
        if rp:
            return rp.can_fetch(self.user_agent, url)
        return True

    def _extract_links(self, html_content: str, base_url: str) -> List[str]:
        """Extracts and normalizes links from HTML."""
        try:
            tree = html.fromstring(html_content)
            links = tree.xpath('//a/@href')
            normalized = []
            for link in links:
                full_url = urljoin(base_url, link)
                # Basic filter to keep only http(s) links
                if full_url.startswith("http"):
                    normalized.append(full_url)
            return normalized
        except Exception:
            return []

    def _pass_filters(self, text: str) -> bool:
        """Applies heuristics to determine if content is worth keeping."""
        if len(text) < 100: # Too short
            return False
        return True

if __name__ == "__main__":
    # Simple test run
    agent = HunterAgent()
    job = HunterJob(
        job_id="test-001",
        keywords=["AI"],
        urls=["https://example.com"],
        max_depth=2
    )
    results = agent.hunt(job)
    print(f"Collected: {len(results)} artifacts")
