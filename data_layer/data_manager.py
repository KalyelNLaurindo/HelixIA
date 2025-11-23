"""
Unified data manager for all storage backends.
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
from .mongodb_client import MongoDBClient
from .postgres_client import PostgresClient
from .minio_client import MinIOClient
import os


class DataManager:
    """Unified interface for all data storage backends."""
    
    def __init__(
        self,
        mongodb_url: Optional[str] = None,
        postgres_url: Optional[str] = None,
        minio_endpoint: Optional[str] = None,
        minio_access_key: Optional[str] = None,
        minio_secret_key: Optional[str] = None
    ):
        """
        Initialize Data Manager.
        
        Args:
            mongodb_url: MongoDB connection string
            postgres_url: PostgreSQL connection string
            minio_endpoint: MinIO endpoint
            minio_access_key: MinIO access key
            minio_secret_key: MinIO secret key
        """
        self.mongodb = MongoDBClient(connection_string=mongodb_url)
        self.postgres = PostgresClient(connection_string=postgres_url)
        self.minio = MinIOClient(
            endpoint=minio_endpoint,
            access_key=minio_access_key,
            secret_key=minio_secret_key
        )
        
        self._connected = False
    
    def connect_all(self) -> Dict[str, bool]:
        """
        Connect to all storage backends.
        
        Returns:
            Dictionary with connection status for each backend
        """
        results = {
            "mongodb": self.mongodb.connect(),
            "postgres": self.postgres.connect(),
            "minio": self.minio.connect(),
        }
        
        if results["mongodb"]:
            # Create indexes
            self.mongodb.create_indexes()
        
        self._connected = all(results.values())
        return results
    
    def disconnect_all(self):
        """Disconnect from all storage backends."""
        self.mongodb.disconnect()
        self.minio.disconnect()
        self._connected = False
    
    def __enter__(self):
        """Context manager entry."""
        self.connect_all()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect_all()
    
    # --- Convenience Methods ---
    
    def save_pipeline_cycle(self, cycle_data: Dict) -> str:
        """Save pipeline cycle to MongoDB."""
        return self.mongodb.save_cycle(cycle_data)
    
    def get_pipeline_cycles(self, limit: int = 50) -> List[Dict]:
        """Get recent pipeline cycles from MongoDB."""
        return self.mongodb.get_cycles(limit=limit)
    
    def save_log(
        self,
        agent: str,
        level: str,
        message: str,
        cycle_id: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """Save log entry to MongoDB."""
        return self.mongodb.insert_log(agent, level, message, cycle_id, metadata)
    
    def get_logs(
        self,
        agent: Optional[str] = None,
        level: Optional[str] = None,
        cycle_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get logs from MongoDB."""
        return self.mongodb.get_logs(agent=agent, level=level, cycle_id=cycle_id, limit=limit)
    
    def register_model(
        self,
        name: str,
        version: str,
        architecture: Optional[str] = None,
        size_mb: Optional[float] = None,
        path: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """Register model metadata in PostgreSQL."""
        return self.postgres.create_model_metadata(
            name, version, architecture, size_mb, path, metadata
        )
    
    def register_dataset(
        self,
        name: str,
        version: str,
        type: str,
        size_mb: Optional[float] = None,
        file_count: Optional[int] = None,
        path: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """Register dataset metadata in PostgreSQL."""
        return self.postgres.create_dataset_metadata(
            name, version, type, size_mb, file_count, path, metadata
        )
    
    def upload_to_storage(
        self,
        file_path: str,
        object_name: Optional[str] = None
    ) -> str:
        """Upload file to MinIO/S3."""
        return self.minio.upload_file(file_path, object_name)
    
    def download_from_storage(
        self,
        object_name: str,
        file_path: str
    ):
        """Download file from MinIO/S3."""
        self.minio.download_file(object_name, file_path)
    
    def get_storage_url(self, object_name: str) -> str:
        """Get presigned URL for object."""
        return self.minio.get_object_url(object_name)

