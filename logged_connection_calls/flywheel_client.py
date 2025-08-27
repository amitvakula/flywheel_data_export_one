#!/usr/bin/env python3
"""
Flywheel Client Module
======================

Streamlined authentication and connection management for Flywheel instances.
Handles both production (ucsf.flywheel.io) and beta (ucsfbeta.flywheel.io) instances.
Logs all API requests for tracking and debugging.
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
import flywheel

# Flywheel instance configurations
FLYWHEEL_INSTANCES = {
    "production": {
        "host": "ucsf.flywheel.io",
        "api_key": "ucsf.flywheel.io:djEHrlKq4YZB5__ESsEEbA_Tzp82fBZx03p_gGZwaeueoCU40cmyE-Tug"
    },
    "beta": {
        "host": "ucsfbeta.flywheel.io", 
        "api_key": "ucsfbeta.flywheel.io:djEO1CvU-XqnzaNJDSKgqbDea_5B0EPcpcD4QOssril2BOjNDKTZtKZrQ"
    }
}

class FlywheelClient:
    """
    Streamlined Flywheel client with logging capabilities.
    """
    
    def __init__(self, instance: str = "production", log_dir: str = "logged_calls"):
        """
        Initialize Flywheel client for specified instance.
        
        Args:
            instance: Either "production" or "beta"
            log_dir: Directory to store API call logs
        """
        if instance not in FLYWHEEL_INSTANCES:
            raise ValueError(f"Instance must be one of: {list(FLYWHEEL_INSTANCES.keys())}")
        
        self.instance = instance
        self.config = FLYWHEEL_INSTANCES[instance]
        self.host = self.config["host"]
        self.api_key = self.config["api_key"]
        self.client = None
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize connection
        self._connect()
    
    def _connect(self):
        """Establish connection to Flywheel instance."""
        try:
            self.client = flywheel.Client(self.api_key)
            user = self.client.get_current_user()
            
            # Log successful connection
            self._log_api_call(
                "connection",
                "connect",
                {"instance": self.instance, "host": self.host},
                {"success": True, "user_email": user.email}
            )
            
            print(f"✅ Connected to Flywheel {self.instance} ({self.host})")
            print(f"👤 User: {user.email}")
            
        except Exception as e:
            # Log failed connection
            self._log_api_call(
                "connection",
                "connect", 
                {"instance": self.instance, "host": self.host},
                {"success": False, "error": str(e)}
            )
            
            print(f"❌ Failed to connect to Flywheel {self.instance} ({self.host}): {e}")
            raise
    
    def _log_api_call(self, category: str, method: str, params: Dict[str, Any], result: Dict[str, Any]):
        """
        Log an API call with timestamp and details.
        
        Args:
            category: Category of API call (e.g., "connection", "project", "session")
            method: Method name being called
            params: Parameters passed to the method
            result: Result or response from the method
        """
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "instance": self.instance,
            "host": self.host,
            "category": category,
            "method": method,
            "parameters": params,
            "result": result
        }
        
        # Create log file with date
        date_str = datetime.now().strftime("%Y-%m-%d")
        log_file = self.log_dir / f"{self.instance}_{date_str}.jsonl"
        
        # Append to log file
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def get_client(self):
        """Get the underlying Flywheel client instance."""
        return self.client
    
    def log_api_call(self, category: str, method: str, params: Dict[str, Any], result: Dict[str, Any]):
        """
        Public method to log API calls from external scripts.
        
        Args:
            category: Category of API call
            method: Method name being called
            params: Parameters passed to the method
            result: Result or response from the method
        """
        self._log_api_call(category, method, params, result)

def get_client(instance: str = "production") -> FlywheelClient:
    """
    Factory function to get a Flywheel client for the specified instance.
    
    Args:
        instance: Either "production" or "beta"
    
    Returns:
        FlywheelClient instance
    """
    return FlywheelClient(instance)

def test_connections():
    """Test connections to both Flywheel instances."""
    print("Testing connections to both Flywheel instances...\n")
    
    results = {}
    
    for instance_name in FLYWHEEL_INSTANCES.keys():
        print(f"Testing {instance_name} instance...")
        try:
            client = FlywheelClient(instance_name)
            # Just test basic connection, don't probe projects
            fw_client = client.get_client()
            user = fw_client.get_current_user()
            results[instance_name] = {
                "success": True,
                "user_email": user.email
            }
            print(f"✅ {instance_name}: Connected successfully!")
        except Exception as e:
            results[instance_name] = {
                "success": False,
                "error": str(e)
            }
            print(f"❌ {instance_name}: Connection failed - {e}")
        print()
    
    return results

if __name__ == "__main__":
    # Test connections when run directly
    test_connections()
