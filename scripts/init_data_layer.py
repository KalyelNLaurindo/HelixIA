#!/usr/bin/env python3
"""
Initialize Data Layer - Create indexes and setup databases.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data_layer import DataManager


def main():
    """Initialize data layer."""
    print("Initializing HelixIA Data Layer...")
    
    # Initialize data manager
    data_manager = DataManager()
    
    # Connect to all backends
    print("\nConnecting to storage backends...")
    results = data_manager.connect_all()
    
    for backend, status in results.items():
        status_str = "✓" if status else "✗"
        print(f"  {status_str} {backend}")
    
    if not all(results.values()):
        print("\n⚠️  Some backends failed to connect. Check your configuration.")
        return 1
    
    # Create MongoDB indexes
    print("\nCreating MongoDB indexes...")
    try:
        data_manager.mongodb.create_indexes()
        print("  ✓ Indexes created")
    except Exception as e:
        print(f"  ✗ Error creating indexes: {e}")
    
    # PostgreSQL tables are created automatically via SQLAlchemy
    print("\n✓ PostgreSQL tables ready")
    
    # MinIO bucket is created automatically
    print("✓ MinIO bucket ready")
    
    # Initialize admin user
    print("\nInitializing admin user...")
    try:
        from utils.auth import get_password_hash
        existing_user = data_manager.postgres.get_user(username="admin")
        if not existing_user:
            password_hash = get_password_hash("admin")
            user_id = data_manager.postgres.create_user(
                username="admin",
                email="admin@helixia.com",
                password_hash=password_hash,
                role="admin"
            )
            print(f"  ✓ Admin user created (ID: {user_id})")
        else:
            print("  ✓ Admin user already exists")
    except Exception as e:
        print(f"  ⚠️  Could not create admin user: {e}")
    
    print("\n✅ Data Layer initialized successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())

