"""
MongoDB client for logs, history, and pipeline states.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
import json
import os


class MongoDBClient:
    """MongoDB client for flexible schema data storage."""
    
    def __init__(
        self,
        connection_string: Optional[str] = None,
        database_name: str = "helixia"
    ):
        """
        Initialize MongoDB client.
        
        Args:
            connection_string: MongoDB connection string
            database_name: Database name
        """
        self.connection_string = connection_string or os.getenv(
            "MONGODB_URL",
            "mongodb://localhost:27017/"
        )
        self.database_name = database_name
        self.client: Optional[MongoClient] = None
        self.db: Optional[Database] = None
        
    def connect(self):
        """Connect to MongoDB."""
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.database_name]
            # Test connection
            self.client.admin.command('ping')
            return True
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MongoDB."""
        if self.client:
            self.client.close()
            self.client = None
            self.db = None
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
    
    # --- Logs Collection ---
    
    def insert_log(
        self,
        agent: str,
        level: str,
        message: str,
        cycle_id: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Insert a log entry.
        
        Args:
            agent: Agent name
            level: Log level (info, warn, error)
            message: Log message
            cycle_id: Optional cycle ID
            metadata: Optional metadata
            
        Returns:
            Inserted document ID
        """
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        log_entry = {
            "timestamp": datetime.utcnow(),
            "agent": agent,
            "level": level,
            "message": message,
            "cycle_id": cycle_id,
            "metadata": metadata or {},
        }
        
        result = self.db.logs.insert_one(log_entry)
        return str(result.inserted_id)
    
    def get_logs(
        self,
        agent: Optional[str] = None,
        level: Optional[str] = None,
        cycle_id: Optional[str] = None,
        limit: int = 100,
        skip: int = 0
    ) -> List[Dict]:
        """
        Get logs with filters.
        
        Args:
            agent: Filter by agent
            level: Filter by level
            cycle_id: Filter by cycle ID
            limit: Maximum number of results
            skip: Number of results to skip
            
        Returns:
            List of log entries
        """
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        query = {}
        if agent:
            query["agent"] = agent
        if level:
            query["level"] = level
        if cycle_id:
            query["cycle_id"] = cycle_id
        
        cursor = self.db.logs.find(query).sort("timestamp", -1).skip(skip).limit(limit)
        return list(cursor)
    
    # --- Pipeline History Collection ---
    
    def save_cycle(self, cycle_data: Dict) -> str:
        """
        Save a pipeline cycle.
        
        Args:
            cycle_data: Cycle data dictionary
            
        Returns:
            Inserted document ID
        """
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        cycle_data["saved_at"] = datetime.utcnow()
        result = self.db.cycles.insert_one(cycle_data)
        return str(result.inserted_id)
    
    def get_cycle(self, cycle_id: str) -> Optional[Dict]:
        """Get a cycle by ID."""
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        return self.db.cycles.find_one({"cycle_id": cycle_id})
    
    def get_cycles(
        self,
        limit: int = 50,
        skip: int = 0
    ) -> List[Dict]:
        """Get recent cycles."""
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        cursor = self.db.cycles.find().sort("started_at", -1).skip(skip).limit(limit)
        return list(cursor)
    
    # --- Pipeline State Collection ---
    
    def save_pipeline_state(self, state: Dict) -> str:
        """
        Save pipeline state.
        
        Args:
            state: Pipeline state dictionary
            
        Returns:
            Inserted document ID
        """
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        state["updated_at"] = datetime.utcnow()
        # Upsert - replace existing state
        result = self.db.pipeline_state.update_one(
            {"_id": "current"},
            {"$set": state},
            upsert=True
        )
        return "current"
    
    def get_pipeline_state(self) -> Optional[Dict]:
        """Get current pipeline state."""
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        return self.db.pipeline_state.find_one({"_id": "current"})
    
    # --- Indexes ---
    
    def create_indexes(self):
        """Create indexes for better performance."""
        if not self.db:
            raise RuntimeError("Not connected to MongoDB")
        
        # Logs indexes
        self.db.logs.create_index([("timestamp", -1)])
        self.db.logs.create_index([("agent", 1), ("timestamp", -1)])
        self.db.logs.create_index([("cycle_id", 1), ("timestamp", -1)])
        
        # Cycles indexes
        self.db.cycles.create_index([("cycle_id", 1)], unique=True)
        self.db.cycles.create_index([("started_at", -1)])
        
        # Pipeline state already has unique _id

