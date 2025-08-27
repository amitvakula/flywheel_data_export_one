#!/usr/bin/env python3
"""
Flywheel Group and Project Enumerator
=====================================

Streamlined enumeration of groups and projects for building local folder structures.
Uses the authentication client from logged_connection_calls.
"""

import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

# Add parent directory to path to import the client
sys.path.append(str(Path(__file__).parent.parent))
from logged_connection_calls.flywheel_client import get_client

class FlywheelEnumerator:
    """
    Enumerates groups and projects for building local folder structures.
    """
    
    def __init__(self, instance: str = "production"):
        """
        Initialize enumerator for specified instance.
        
        Args:
            instance: Either "production" or "beta"
        """
        self.client = get_client(instance)
        self.fw = self.client.get_client()
        self.instance = instance
    
    def get_all_groups(self) -> List[Dict[str, Any]]:
        """Get all groups accessible to the user."""
        try:
            groups = list(self.fw.groups())
            
            group_data = []
            for group in groups:
                group_info = {
                    "id": group.id,
                    "label": group.label,
                    "created": group.created.isoformat() if group.created else None,
                    "modified": group.modified.isoformat() if group.modified else None
                }
                group_data.append(group_info)
            
            # Log the API call
            self.client.log_api_call(
                "group",
                "get_all_groups",
                {},
                {"success": True, "count": len(group_data)}
            )
            
            return group_data
            
        except Exception as e:
            self.client.log_api_call(
                "group",
                "get_all_groups",
                {},
                {"success": False, "error": str(e)}
            )
            raise
    
    def get_all_projects(self) -> List[Dict[str, Any]]:
        """Get all projects accessible to the user."""
        try:
            projects = list(self.fw.projects())
            
            # Get groups for lookup
            groups = {g.id: g.label for g in self.fw.groups()}
            
            project_data = []
            for project in projects:
                group_id = project.group if project.group else None
                group_label = groups.get(group_id) if group_id else None
                
                project_info = {
                    "id": project.id,
                    "label": project.label,
                    "description": project.description,
                    "group_id": group_id,
                    "group_label": group_label,
                    "created": project.created.isoformat() if project.created else None,
                    "modified": project.modified.isoformat() if project.modified else None
                }
                project_data.append(project_info)
            
            # Log the API call
            self.client.log_api_call(
                "project",
                "get_all_projects",
                {},
                {"success": True, "count": len(project_data)}
            )
            
            return project_data
            
        except Exception as e:
            self.client.log_api_call(
                "project",
                "get_all_projects",
                {},
                {"success": False, "error": str(e)}
            )
            raise
    
    def get_projects_in_group(self, group_id: str) -> List[Dict[str, Any]]:
        """Get all projects in a specific group."""
        try:
            group = self.fw.get_group(group_id)
            projects = list(group.projects())
            
            project_data = []
            for project in projects:
                project_info = {
                    "id": project.id,
                    "label": project.label,
                    "description": project.description,
                    "group_id": group.id,
                    "group_label": group.label,
                    "created": project.created.isoformat() if project.created else None,
                    "modified": project.modified.isoformat() if project.modified else None
                }
                project_data.append(project_info)
            
            # Log the API call
            self.client.log_api_call(
                "project",
                "get_projects_in_group",
                {"group_id": group_id},
                {"success": True, "count": len(project_data)}
            )
            
            return project_data
            
        except Exception as e:
            self.client.log_api_call(
                "project",
                "get_projects_in_group",
                {"group_id": group_id},
                {"success": False, "error": str(e)}
            )
            raise
    
    def get_hierarchy_summary(self) -> Dict[str, Any]:
        """Get a complete hierarchy summary of groups and projects."""
        try:
            groups = self.get_all_groups()
            projects = self.get_all_projects()
            
            # Organize projects by group
            projects_by_group = {}
            for project in projects:
                group_id = project.get("group_id")
                if group_id not in projects_by_group:
                    projects_by_group[group_id] = []
                projects_by_group[group_id].append(project)
            
            hierarchy = {
                "instance": self.instance,
                "timestamp": datetime.now().isoformat(),
                "groups": groups,
                "projects": projects,
                "projects_by_group": projects_by_group,
                "summary": {
                    "total_groups": len(groups),
                    "total_projects": len(projects),
                    "groups_with_projects": len([g for g in groups if g["id"] in projects_by_group])
                }
            }
            
            # Log the API call
            self.client.log_api_call(
                "hierarchy",
                "get_hierarchy_summary",
                {},
                {"success": True, "summary": hierarchy["summary"]}
            )
            
            return hierarchy
            
        except Exception as e:
            self.client.log_api_call(
                "hierarchy",
                "get_hierarchy_summary",
                {},
                {"success": False, "error": str(e)}
            )
            raise

def enumerate_instance(instance: str = "production") -> Dict[str, Any]:
    """
    Convenience function to enumerate an entire instance.
    
    Args:
        instance: Either "production" or "beta"
    
    Returns:
        Complete hierarchy summary
    """
    enumerator = FlywheelEnumerator(instance)
    return enumerator.get_hierarchy_summary()

def enumerate_both_instances() -> Dict[str, Any]:
    """
    Enumerate both production and beta instances.
    
    Returns:
        Dictionary with both instances' hierarchies
    """
    results = {}
    
    for instance in ["production", "beta"]:
        try:
            results[instance] = enumerate_instance(instance)
        except Exception as e:
            results[instance] = {"error": str(e)}
    
    return results

if __name__ == "__main__":
    # Test enumeration when run directly
    print("Enumerating both Flywheel instances...\n")
    
    results = enumerate_both_instances()
    
    for instance, data in results.items():
        print(f"=== {instance.upper()} INSTANCE ===")
        if "error" in data:
            print(f"❌ Error: {data['error']}")
        else:
            summary = data["summary"]
            print(f"✅ Groups: {summary['total_groups']}")
            print(f"✅ Projects: {summary['total_projects']}")
            print(f"✅ Groups with projects: {summary['groups_with_projects']}")
        print()
