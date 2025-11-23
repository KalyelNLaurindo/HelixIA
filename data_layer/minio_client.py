"""
MinIO/S3 client for heavy file storage.
"""

from typing import Optional, List, BinaryIO, Dict
from pathlib import Path
import os
from minio import Minio
from minio.error import S3Error
from io import BytesIO


class MinIOClient:
    """MinIO/S3 client for object storage."""
    
    def __init__(
        self,
        endpoint: Optional[str] = None,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        secure: bool = False,
        bucket_name: str = "helixia"
    ):
        """
        Initialize MinIO client.
        
        Args:
            endpoint: MinIO endpoint (e.g., "localhost:9000")
            access_key: Access key
            secret_key: Secret key
            secure: Use HTTPS
            bucket_name: Default bucket name
        """
        self.endpoint = endpoint or os.getenv("MINIO_ENDPOINT", "localhost:9000")
        self.access_key = access_key or os.getenv("MINIO_ACCESS_KEY", "minioadmin")
        self.secret_key = secret_key or os.getenv("MINIO_SECRET_KEY", "minioadmin")
        self.secure = secure or os.getenv("MINIO_SECURE", "false").lower() == "true"
        self.bucket_name = bucket_name
        
        self.client: Optional[Minio] = None
        self._initialized = False
    
    def connect(self):
        """Connect to MinIO and ensure bucket exists."""
        try:
            self.client = Minio(
                self.endpoint,
                access_key=self.access_key,
                secret_key=self.secret_key,
                secure=self.secure
            )
            
            # Ensure bucket exists
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
            
            self._initialized = True
            return True
        except Exception as e:
            print(f"Error connecting to MinIO: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MinIO."""
        self.client = None
        self._initialized = False
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
    
    # --- File Operations ---
    
    def upload_file(
        self,
        file_path: str,
        object_name: Optional[str] = None,
        content_type: Optional[str] = None
    ) -> str:
        """
        Upload a file to MinIO.
        
        Args:
            file_path: Local file path
            object_name: Object name in bucket (defaults to file name)
            content_type: Content type (auto-detected if not provided)
            
        Returns:
            Object name
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        object_name = object_name or path.name
        
        try:
            self.client.fput_object(
                self.bucket_name,
                object_name,
                file_path,
                content_type=content_type
            )
            return object_name
        except S3Error as e:
            raise RuntimeError(f"Error uploading file: {e}")
    
    def upload_data(
        self,
        data: bytes,
        object_name: str,
        content_type: Optional[str] = None
    ) -> str:
        """
        Upload data from memory.
        
        Args:
            data: Data bytes
            object_name: Object name in bucket
            content_type: Content type
            
        Returns:
            Object name
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        try:
            data_stream = BytesIO(data)
            self.client.put_object(
                self.bucket_name,
                object_name,
                data_stream,
                length=len(data),
                content_type=content_type
            )
            return object_name
        except S3Error as e:
            raise RuntimeError(f"Error uploading data: {e}")
    
    def download_file(
        self,
        object_name: str,
        file_path: str
    ):
        """
        Download a file from MinIO.
        
        Args:
            object_name: Object name in bucket
            file_path: Local file path to save
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        try:
            self.client.fget_object(self.bucket_name, object_name, file_path)
        except S3Error as e:
            raise RuntimeError(f"Error downloading file: {e}")
    
    def download_data(self, object_name: str) -> bytes:
        """
        Download data to memory.
        
        Args:
            object_name: Object name in bucket
            
        Returns:
            Data bytes
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        try:
            response = self.client.get_object(self.bucket_name, object_name)
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            raise RuntimeError(f"Error downloading data: {e}")
    
    def list_objects(
        self,
        prefix: Optional[str] = None,
        recursive: bool = True
    ) -> List[str]:
        """
        List objects in bucket.
        
        Args:
            prefix: Object prefix filter
            recursive: Recursive listing
            
        Returns:
            List of object names
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        try:
            objects = self.client.list_objects(
                self.bucket_name,
                prefix=prefix,
                recursive=recursive
            )
            return [obj.object_name for obj in objects]
        except S3Error as e:
            raise RuntimeError(f"Error listing objects: {e}")
    
    def delete_object(self, object_name: str):
        """
        Delete an object.
        
        Args:
            object_name: Object name in bucket
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        try:
            self.client.remove_object(self.bucket_name, object_name)
        except S3Error as e:
            raise RuntimeError(f"Error deleting object: {e}")
    
    def get_object_url(self, object_name: str, expires_seconds: int = 3600) -> str:
        """
        Get presigned URL for object access.
        
        Args:
            object_name: Object name in bucket
            expires_seconds: URL expiration time in seconds
            
        Returns:
            Presigned URL
        """
        if not self._initialized:
            raise RuntimeError("Not connected to MinIO")
        
        try:
            return self.client.presigned_get_object(
                self.bucket_name,
                object_name,
                expires=expires_seconds
            )
        except S3Error as e:
            raise RuntimeError(f"Error generating URL: {e}")

