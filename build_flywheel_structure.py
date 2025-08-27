#!/usr/bin/env python3
"""
Build Flywheel Structure
=======================

Creates a local folder structure that mirrors the Flywheel hierarchy:
- Sites (ucsf.flywheel.io, ucsfbeta.flywheel.io)
- Groups within each site
- Projects within each group
- Detailed metadata JSONs for each entity
"""

import sys
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# Add subdirectories to path
sys.path.append(str(Path(__file__).parent / "logged_connection_calls"))
sys.path.append(str(Path(__file__).parent / "logged_group_and_project_querying"))

from flywheel_client import get_client
from flywheel_enumerator import FlywheelEnumerator

class FlywheelStructureBuilder:
    """
    Builds local folder structure mirroring Flywheel hierarchy.
    """
    
    def __init__(self, output_dir: str = "flywheel_structure"):
        """
        Initialize the structure builder.
        
        Args:
            output_dir: Directory to create the structure in
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Flywheel instance configurations
        self.instances = {
            "production": {
                "host": "ucsf.flywheel.io",
                "name": "ucsf.flywheel.io"
            },
            "beta": {
                "host": "ucsfbeta.flywheel.io", 
                "name": "ucsfbeta.flywheel.io"
            }
        }
    
    def build_complete_structure(self):
        """Build the complete Flywheel structure for both instances."""
        print("Building Flywheel structure...")
        
        overall_summary = {
            "export_timestamp": datetime.now().isoformat(),
            "instances": {}
        }
        
        for instance_name, config in self.instances.items():
            print(f"\n=== Processing {instance_name} instance ({config['name']}) ===")
            
            try:
                instance_summary = self.build_instance_structure(instance_name, config)
                overall_summary["instances"][instance_name] = instance_summary
                
            except Exception as e:
                print(f"❌ Error processing {instance_name}: {e}")
                overall_summary["instances"][instance_name] = {"error": str(e)}
        
        # Save overall summary
        summary_file = self.output_dir / "export_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(overall_summary, f, indent=2)
        
        print(f"\n✅ Complete structure built in: {self.output_dir}")
        print(f"📄 Overall summary: {summary_file}")
        
        return overall_summary
    
    def build_instance_structure(self, instance_name: str, config: Dict[str, str]) -> Dict[str, Any]:
        """Build structure for a single Flywheel instance."""
        
        # Create instance directory
        instance_dir = self.output_dir / config["name"]
        instance_dir.mkdir(exist_ok=True)
        
        # Get enumerator for this instance
        enumerator = FlywheelEnumerator(instance_name)
        
        # Get hierarchy data
        hierarchy = enumerator.get_hierarchy_summary()
        
        # Create instance metadata
        instance_metadata = {
            "instance_name": instance_name,
            "host": config["host"],
            "export_timestamp": datetime.now().isoformat(),
            "summary": hierarchy["summary"],
            "groups_count": len(hierarchy["groups"]),
            "projects_count": len(hierarchy["projects"])
        }
        
        # Save instance metadata
        instance_meta_file = instance_dir / "instance_metadata.json"
        with open(instance_meta_file, 'w') as f:
            json.dump(instance_metadata, f, indent=2)
        
        print(f"  📁 Created instance directory: {instance_dir}")
        print(f"  📄 Instance metadata: {instance_meta_file}")
        
        # Process groups
        groups_summary = self.process_groups(instance_dir, hierarchy)
        instance_metadata["groups"] = groups_summary
        
        # Save updated instance metadata
        with open(instance_meta_file, 'w') as f:
            json.dump(instance_metadata, f, indent=2)
        
        return instance_metadata
    
    def process_groups(self, instance_dir: Path, hierarchy: Dict[str, Any]) -> Dict[str, Any]:
        """Process all groups in an instance."""
        
        groups_summary = {}
        
        for group in hierarchy["groups"]:
            group_id = group["id"]
            group_label = group["label"]
            
            print(f"  📂 Processing group: {group_label} ({group_id})")
            
            # Create group directory
            group_dir = instance_dir / group_label
            group_dir.mkdir(exist_ok=True)
            
            # Get projects for this group
            group_projects = hierarchy["projects_by_group"].get(group_id, [])
            
            # Create group metadata
            group_metadata = {
                "group_id": group_id,
                "group_label": group_label,
                "created": group["created"],
                "modified": group["modified"],
                "projects_count": len(group_projects),
                "export_timestamp": datetime.now().isoformat()
            }
            
            # Save group metadata
            group_meta_file = group_dir / "group_metadata.json"
            with open(group_meta_file, 'w') as f:
                json.dump(group_metadata, f, indent=2)
            
            # Process projects in this group
            projects_summary = self.process_projects(group_dir, group_projects)
            group_metadata["projects"] = projects_summary
            
            # Save updated group metadata
            with open(group_meta_file, 'w') as f:
                json.dump(group_metadata, f, indent=2)
            
            # Create group manifest (list of all projects)
            group_manifest = {
                "group_id": group_id,
                "group_label": group_label,
                "projects": [
                    {
                        "id": project["id"],
                        "label": project["label"],
                        "description": project["description"],
                        "created": project["created"],
                        "modified": project["modified"]
                    }
                    for project in group_projects
                ],
                "export_timestamp": datetime.now().isoformat()
            }
            
            manifest_file = group_dir / "projects_manifest.json"
            with open(manifest_file, 'w') as f:
                json.dump(group_manifest, f, indent=2)
            
            groups_summary[group_id] = {
                "label": group_label,
                "projects_count": len(group_projects),
                "directory": str(group_dir.relative_to(self.output_dir))
            }
        
        return groups_summary
    
    def process_projects(self, group_dir: Path, projects: list) -> Dict[str, Any]:
        """Process all projects in a group."""
        
        projects_summary = {}
        
        for project in projects:
            project_id = project["id"]
            project_label = project["label"]
            
            print(f"    📄 Processing project: {project_label} ({project_id})")
            
            # Create project directory
            project_dir = group_dir / project_label
            project_dir.mkdir(exist_ok=True)
            
            # Create project metadata
            project_metadata = {
                "project_id": project_id,
                "project_label": project_label,
                "description": project["description"],
                "group_id": project["group_id"],
                "group_label": project["group_label"],
                "created": project["created"],
                "modified": project["modified"],
                "export_timestamp": datetime.now().isoformat(),
                "note": "This is a placeholder for project-level metadata. Subject/session data will be added in the next phase."
            }
            
            # Save project metadata
            project_meta_file = project_dir / "project_metadata.json"
            with open(project_meta_file, 'w') as f:
                json.dump(project_metadata, f, indent=2)
            
            # Create placeholder for future data
            placeholders = {
                "subjects": "Subject data will be exported here",
                "sessions": "Session data will be exported here", 
                "acquisitions": "Acquisition data will be exported here",
                "files": "File inventory will be exported here"
            }
            
            for name, description in placeholders.items():
                placeholder_file = project_dir / f"{name}_placeholder.txt"
                with open(placeholder_file, 'w') as f:
                    f.write(f"{description}\n")
                    f.write(f"Export timestamp: {datetime.now().isoformat()}\n")
            
            projects_summary[project_id] = {
                "label": project_label,
                "directory": str(project_dir.relative_to(self.output_dir))
            }
        
        return projects_summary

def main():
    """Main function to build the complete Flywheel structure."""
    builder = FlywheelStructureBuilder()
    summary = builder.build_complete_structure()
    
    # Print final summary
    print(f"\n📊 Export Summary:")
    for instance_name, instance_data in summary["instances"].items():
        if "error" in instance_data:
            print(f"  {instance_name}: ❌ {instance_data['error']}")
        else:
            print(f"  {instance_name}: ✅ {instance_data['groups_count']} groups, {instance_data['projects_count']} projects")

if __name__ == "__main__":
    main()

