from pathlib import Path
from typing import List, Optional
import os

def ensure_dir(path: Path) -> Path:
    """Ensures directory exists, creates if not."""
    path.mkdir(parents=True, exist_ok=True)
    return path

def list_files(
    directory: Path,
    extension: Optional[str] = None,
    recursive: bool = False
) -> List[Path]:
    """
    Lists files in a directory with optional filtering.
    
    Args:
        directory: Directory to search
        extension: File extension filter (e.g., '.json')
        recursive: Search recursively
    
    Returns:
        List of file paths
    """
    if not directory.exists():
        return []
    
    pattern = f"**/*{extension}" if recursive and extension else "*"
    if extension and not recursive:
        pattern = f"*{extension}"
    elif not extension and recursive:
        pattern = "**/*"
    
    files = [f for f in directory.glob(pattern) if f.is_file()]
    return sorted(files)

def get_file_size_mb(path: Path) -> float:
    """Returns file size in MB."""
    if not path.exists():
        return 0.0
    return path.stat().st_size / (1024 * 1024)

def safe_read_json(path: Path) -> dict:
    """Safely reads JSON file, returns empty dict on error."""
    try:
        import json
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

def safe_write_json(path: Path, data: dict):
    """Safely writes JSON file."""
    import json
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
