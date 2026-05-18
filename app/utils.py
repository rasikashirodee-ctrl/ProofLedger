import hashlib
import json
import os
from datetime import datetime

def hash_data(data):
    """Create SHA-256 hash of data"""
    if isinstance(data, dict):
        data = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()

def get_timestamp():
    """Get current timestamp as string"""
    return datetime.now().isoformat()

def ensure_directory(path):
    """Ensure directory exists"""
    os.makedirs(path, exist_ok=True)