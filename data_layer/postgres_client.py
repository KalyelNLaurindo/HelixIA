"""
PostgreSQL client for metadata, versions, and users.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.postgresql import UUID
import uuid
import os

Base = declarative_base()


# --- Models ---

class ModelMetadata(Base):
    """Model metadata table."""
    __tablename__ = "model_metadata"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False)
    version = Column(String(50), nullable=False)
    architecture = Column(String(100))
    size_mb = Column(Float)
    path = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_json = Column(JSON)


class DatasetMetadata(Base):
    """Dataset metadata table."""
    __tablename__ = "dataset_metadata"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False)
    version = Column(String(50), nullable=False)
    type = Column(String(50))  # raw, processed
    size_mb = Column(Float)
    file_count = Column(Integer)
    path = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_json = Column(JSON)


class User(Base):
    """User table."""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="user")  # admin, user
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SystemVersion(Base):
    """System version tracking."""
    __tablename__ = "system_versions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    component = Column(String(100), nullable=False)
    version = Column(String(50), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class PostgresClient:
    """PostgreSQL client for structured data storage."""
    
    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialize PostgreSQL client.
        
        Args:
            connection_string: PostgreSQL connection string
        """
        self.connection_string = connection_string or os.getenv(
            "DATABASE_URL",
            "postgresql://helixia:dev_password@localhost:5432/helixia_db"
        )
        self.engine = None
        self.SessionLocal = None
        self._initialized = False
    
    def connect(self):
        """Connect to PostgreSQL and create tables."""
        try:
            self.engine = create_engine(self.connection_string)
            self.SessionLocal = sessionmaker(bind=self.engine)
            
            # Create all tables
            Base.metadata.create_all(self.engine)
            
            self._initialized = True
            return True
        except Exception as e:
            print(f"Error connecting to PostgreSQL: {e}")
            return False
    
    def get_session(self) -> Session:
        """Get a database session."""
        if not self._initialized:
            raise RuntimeError("Not connected to PostgreSQL")
        return self.SessionLocal()
    
    # --- Model Metadata ---
    
    def create_model_metadata(
        self,
        name: str,
        version: str,
        architecture: Optional[str] = None,
        size_mb: Optional[float] = None,
        path: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """Create model metadata entry."""
        session = self.get_session()
        try:
            model = ModelMetadata(
                name=name,
                version=version,
                architecture=architecture,
                size_mb=size_mb,
                path=path,
                metadata_json=metadata
            )
            session.add(model)
            session.commit()
            return str(model.id)
        finally:
            session.close()
    
    def get_model_metadata(self, name: Optional[str] = None) -> List[Dict]:
        """Get model metadata."""
        session = self.get_session()
        try:
            query = session.query(ModelMetadata)
            if name:
                query = query.filter(ModelMetadata.name == name)
            models = query.order_by(ModelMetadata.created_at.desc()).all()
            return [self._model_to_dict(m) for m in models]
        finally:
            session.close()
    
    # --- Dataset Metadata ---
    
    def create_dataset_metadata(
        self,
        name: str,
        version: str,
        type: str,
        size_mb: Optional[float] = None,
        file_count: Optional[int] = None,
        path: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """Create dataset metadata entry."""
        session = self.get_session()
        try:
            dataset = DatasetMetadata(
                name=name,
                version=version,
                type=type,
                size_mb=size_mb,
                file_count=file_count,
                path=path,
                metadata_json=metadata
            )
            session.add(dataset)
            session.commit()
            return str(dataset.id)
        finally:
            session.close()
    
    def get_dataset_metadata(self, name: Optional[str] = None) -> List[Dict]:
        """Get dataset metadata."""
        session = self.get_session()
        try:
            query = session.query(DatasetMetadata)
            if name:
                query = query.filter(DatasetMetadata.name == name)
            datasets = query.order_by(DatasetMetadata.created_at.desc()).all()
            return [self._dataset_to_dict(d) for d in datasets]
        finally:
            session.close()
    
    # --- Users ---
    
    def create_user(
        self,
        username: str,
        email: str,
        password_hash: str,
        role: str = "user"
    ) -> str:
        """Create a user."""
        session = self.get_session()
        try:
            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                role=role
            )
            session.add(user)
            session.commit()
            return str(user.id)
        finally:
            session.close()
    
    def get_user(self, username: Optional[str] = None, email: Optional[str] = None) -> Optional[Dict]:
        """Get user by username or email."""
        session = self.get_session()
        try:
            query = session.query(User)
            if username:
                query = query.filter(User.username == username)
            elif email:
                query = query.filter(User.email == email)
            user = query.first()
            return self._user_to_dict(user) if user else None
        finally:
            session.close()
    
    # --- Helper methods ---
    
    def _model_to_dict(self, model: ModelMetadata) -> Dict:
        """Convert model to dictionary."""
        return {
            "id": str(model.id),
            "name": model.name,
            "version": model.version,
            "architecture": model.architecture,
            "size_mb": model.size_mb,
            "path": model.path,
            "created_at": model.created_at.isoformat() if model.created_at else None,
            "updated_at": model.updated_at.isoformat() if model.updated_at else None,
            "metadata": model.metadata_json,
        }
    
    def _dataset_to_dict(self, dataset: DatasetMetadata) -> Dict:
        """Convert dataset to dictionary."""
        return {
            "id": str(dataset.id),
            "name": dataset.name,
            "version": dataset.version,
            "type": dataset.type,
            "size_mb": dataset.size_mb,
            "file_count": dataset.file_count,
            "path": dataset.path,
            "created_at": dataset.created_at.isoformat() if dataset.created_at else None,
            "updated_at": dataset.updated_at.isoformat() if dataset.updated_at else None,
            "metadata": dataset.metadata_json,
        }
    
    def _user_to_dict(self, user: User, include_password: bool = False) -> Dict:
        """Convert user to dictionary (without password by default)."""
        user_dict = {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "active": user.active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }
        if include_password:
            user_dict["password_hash"] = user.password_hash
        return user_dict
    
    def get_user_with_password(self, username: Optional[str] = None, email: Optional[str] = None) -> Optional[Dict]:
        """Get user by username or email with password hash."""
        session = self.get_session()
        try:
            query = session.query(User)
            if username:
                query = query.filter(User.username == username)
            elif email:
                query = query.filter(User.email == email)
            user = query.first()
            return self._user_to_dict(user, include_password=True) if user else None
        finally:
            session.close()

