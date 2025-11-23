#!/usr/bin/env python3
"""
Initialize default admin user in PostgreSQL.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data_layer import DataManager
from utils.auth import get_password_hash


def main():
    """Initialize admin user."""
    print("Initializing default admin user...")
    
    # Initialize data manager
    data_manager = DataManager()
    
    # Connect to PostgreSQL
    if not data_manager.postgres.connect():
        print("✗ Failed to connect to PostgreSQL")
        return 1
    
    # Check if admin user exists
    existing_user = data_manager.postgres.get_user(username="admin")
    
    if existing_user:
        print("✓ Admin user already exists")
        return 0
    
    # Create admin user
    try:
        password_hash = get_password_hash("admin")
        user_id = data_manager.postgres.create_user(
            username="admin",
            email="admin@helixia.com",
            password_hash=password_hash,
            role="admin"
        )
        print(f"✓ Admin user created successfully (ID: {user_id})")
        print("  Username: admin")
        print("  Password: admin")
        print("  ⚠️  Please change the password in production!")
        return 0
    except Exception as e:
        print(f"✗ Error creating admin user: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

