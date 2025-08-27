#!/usr/bin/env python3
"""
Export Status Audit Script
==========================

Audits the status of Flywheel export scripts across all projects.
This script does NOT write to the filesystem - it's a read-only audit.
"""

import os
import glob
from datetime import datetime
from tabulate import tabulate
import re
import subprocess

def find_project_scripts(base_dir="."):
    """Find all export scripts in the directory structure."""
    pattern = os.path.join(base_dir, "**", "attempt_bulk_transfer_on_blank_folder.sh")
    return glob.glob(pattern, recursive=True)

def parse_sync_progress(sync_log_path, audit_log_path):
    """Parse sync log to get current progress and time estimates for in-progress exports."""
    try:
        # Get sync start time from audit log
        sync_start_time = None
        try:
            with open(audit_log_path, 'r') as f:
                audit_content = f.read()
                lines = audit_content.strip().split('\n')
                for line in lines:
                    if "Starting sync at:" in line:
                        time_str = line.split("Starting sync at:")[1].strip()
                        sync_start_time = datetime.strptime(time_str, "%a %b %d %H:%M:%S PDT %Y")
                        break
        except Exception as e:
            return f"Error reading audit log: {e}"
        
        if not sync_start_time:
            return "Could not determine sync start time"
        
        # Calculate elapsed time
        elapsed = datetime.now() - sync_start_time
        elapsed_seconds = elapsed.total_seconds()
        
        # Read sync log for progress
        with open(sync_log_path, 'r') as f:
            content = f.read()
        
        # Look for the last progress line
        lines = content.strip().split('\n')
        progress_lines = [line for line in lines if 'Syncing ' in line and '/' in line]
        
        if not progress_lines:
            return f"Running for {elapsed_seconds:.0f}s (no progress info)"
        
        last_progress = progress_lines[-1]
        
        # Extract progress info: "Syncing 449/157207 - 2.1 MB/s"
        match = re.search(r'Syncing (\d+)/(\d+)', last_progress)
        if match:
            current, total = match.groups()
            current = int(current)
            total = int(total)
            
            if current == 0:
                return f"Running for {elapsed_seconds:.0f}s (0/{total} files)"
            
            # Calculate progress percentage
            progress_pct = (current / total) * 100
            
            # Calculate estimated total time and remaining time
            if elapsed_seconds > 0:
                estimated_total_seconds = (elapsed_seconds / current) * total
                remaining_seconds = estimated_total_seconds - elapsed_seconds
                
                # Format time strings
                elapsed_str = format_time(elapsed_seconds)
                remaining_str = format_time(remaining_seconds)
                
                return f"{current}/{total} files ({progress_pct:.1f}%) - {elapsed_str} elapsed, ~{remaining_str} remaining"
            else:
                return f"{current}/{total} files ({progress_pct:.1f}%) - just started"
        
        # Fallback for different formats
        return f"Running for {elapsed_seconds:.0f}s - {last_progress.strip()}"
        
    except Exception as e:
        return f"Error reading sync log: {e}"

def format_time(seconds):
    """Format seconds into human readable time string."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.0f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"

def check_project_status(script_path):
    project_dir = os.path.dirname(script_path)
    project_name = os.path.relpath(project_dir, ".")
    
    cli_export_dir = os.path.join(project_dir, "cli_export")
    has_export_dir = os.path.exists(cli_export_dir)
    
    sync_logs = glob.glob(os.path.join(project_dir, "sync_*.log"))
    audit_logs = glob.glob(os.path.join(project_dir, "audit_*.log"))
    has_logs = len(sync_logs) > 0 and len(audit_logs) > 0
    
    export_dir_empty = False
    if has_export_dir:
        export_dir_empty = len(os.listdir(cli_export_dir)) == 0
    
    if has_logs:
        # Check audit log for completion markers
        latest_audit_log = max(audit_logs, key=os.path.getctime)
        try:
            with open(latest_audit_log, 'r') as f:
                audit_content = f.read()
            
            # Check for completion indicators
            if "🎉 SUCCESS: Flywheel export completed successfully!" in audit_content:
                status = "COMPLETED"
                # Extract completion time
                lines = audit_content.strip().split('\n')
                for line in lines:
                    if "Script execution completed at:" in line:
                        completion_time = line.split(":", 1)[1].strip()
                        status_info = f"Completed at {completion_time}"
                        break
                else:
                    status_info = "Export completed successfully"
                    
            elif "=== Final Summary ===" in audit_content:
                status = "COMPLETED"
                status_info = "Export completed (found final summary)"
            elif "Starting sync at:" in audit_content:
                # Check if it ends with sync start (in progress)
                lines = audit_content.strip().split('\n')
                if lines and "Starting sync at:" in lines[-1]:
                    status = "IN_PROGRESS"
                    # Parse sync log for progress
                    if sync_logs:
                        latest_sync_log = max(sync_logs, key=os.path.getctime)
                        progress_info = parse_sync_progress(latest_sync_log, latest_audit_log)
                        status_info = f"In progress: {progress_info}"
                    else:
                        status_info = "Export in progress (sync started but not completed)"
                else:
                    status = "UNKNOWN"
                    status_info = "Audit log exists but status unclear"
            else:
                status = "UNKNOWN"
                status_info = "Audit log exists but no clear status indicators"
                
        except Exception as e:
            status = "ERROR"
            status_info = f"Error reading audit log: {e}"
            
    elif has_export_dir and not export_dir_empty:
        status = "IN_PROGRESS"
        status_info = "Export directory has content but no logs found"
    elif has_export_dir and export_dir_empty:
        status = "NOT_STARTED"
        status_info = "Export directory exists but is empty - not started"
    else:
        status = "NOT_STARTED"
        status_info = "No export directory found - not started"
    
    return {
        'project': project_name,
        'status': status,
        'status_info': status_info,
        'has_export_dir': has_export_dir,
        'export_dir_empty': export_dir_empty,
        'has_logs': has_logs,
        'sync_logs': sync_logs,
        'audit_logs': audit_logs
    }

def audit_all_projects():
    """Audit all projects and return comprehensive status."""
    print("🔍 Flywheel Export Status Audit")
    print("=" * 50)
    print()
    
    # Find all project scripts
    scripts = find_project_scripts()
    print(f"Found {len(scripts)} project scripts")
    print()
    
    # Check status of each project
    project_statuses = []
    for script in sorted(scripts):
        status = check_project_status(script)
        project_statuses.append(status)
    
    # Group by status
    completed = [p for p in project_statuses if p['status'] == 'COMPLETED']
    in_progress = [p for p in project_statuses if p['status'] == 'IN_PROGRESS']
    not_started = [p for p in project_statuses if p['status'] == 'NOT_STARTED']
    
    # Print summary
    print("📊 STATUS SUMMARY")
    print("-" * 30)
    print(f"✅ Completed: {len(completed)}")
    print(f"🔄 In Progress: {len(in_progress)}")
    print(f"❌ Not Started: {len(not_started)}")
    print(f"📁 Total Projects: {len(project_statuses)}")
    print()
    
    # Print detailed status for each category
    if completed:
        print("✅ COMPLETED PROJECTS:")
        print("-" * 25)
        for project in completed:
            print(f"  • {project['project']}")
            print(f"    {project['status_info']}")
        print()
    
    if in_progress:
        print("🔄 IN PROGRESS PROJECTS:")
        print("-" * 25)
        for project in in_progress:
            print(f"  • {project['project']}")
            print(f"    {project['status_info']}")
        print()
    
    if not_started:
        print("❌ NOT STARTED PROJECTS:")
        print("-" * 25)
        for project in not_started:
            print(f"  • {project['project']}")
            print(f"    {project['status_info']}")
        print()
    
    # Print recommendations
    print("💡 RECOMMENDATIONS:")
    print("-" * 20)
    if not_started:
        print(f"• {len(not_started)} projects need to be started")
        print("• Consider running exports in parallel using screen sessions")
    if in_progress:
        print(f"• {len(in_progress)} projects may need investigation")
        print("• Check if exports failed or are still running")
    if completed:
        print(f"• {len(completed)} projects successfully completed")
        print("• Review log files for any issues")
    
    return project_statuses

def get_storage_info():
    """Get disk space and exported files size information."""
    try:
        # Get current directory disk usage
        current_dir = os.getcwd()
        
        # Get disk space info using df
        df_result = subprocess.run(['df', '-h', current_dir], 
                                 capture_output=True, text=True, check=True)
        df_lines = df_result.stdout.strip().split('\n')
        
        # Parse df output (skip header line)
        if len(df_lines) >= 2:
            parts = df_lines[1].split()
            if len(parts) >= 4:
                total_space = parts[1]
                used_space = parts[2] 
                available_space = parts[3]
                usage_percent = parts[4]
        
        # Calculate size of cli_export directories only
        export_dir_size = 0
        export_file_count = 0
        
        for root, dirs, files in os.walk(current_dir):
            # Only count files in cli_export directories
            if 'cli_export' in root.split(os.sep):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        file_size = os.path.getsize(file_path)
                        export_dir_size += file_size
                        export_file_count += 1
                    except (OSError, FileNotFoundError):
                        continue
        
        # Convert to human readable
        def format_size(size_bytes):
            if size_bytes < 1024:
                return f"{size_bytes} B"
            elif size_bytes < 1024**2:
                return f"{size_bytes/1024:.1f} KB"
            elif size_bytes < 1024**3:
                return f"{size_bytes/1024**2:.1f} MB"
            else:
                return f"{size_bytes/1024**3:.1f} GB"
        
        export_size_str = format_size(export_dir_size)
        
        return {
            'total_space': total_space,
            'used_space': used_space,
            'available_space': available_space,
            'usage_percent': usage_percent,
            'export_size': export_size_str,
            'export_file_count': export_file_count
        }
        
    except Exception as e:
        return {
            'error': f"Error getting storage info: {e}"
        }

def main():
    print("🔍 Flywheel Export Status Audit")
    print("=" * 50)
    
    scripts = find_project_scripts()
    print(f"\nFound {len(scripts)} project scripts\n")
    
    if not scripts:
        print("No export scripts found!")
        return
    
    # Check status of each project
    results = []
    for script in scripts:
        result = check_project_status(script)
        results.append(result)
    
    # Prepare table data
    table_data = []
    for result in results:
        status_icon = {
            "COMPLETED": "✅",
            "IN_PROGRESS": "🔄", 
            "NOT_STARTED": "❌",
            "UNKNOWN": "❓",
            "ERROR": "💥"
        }.get(result['status'], "❓")
        
        table_data.append([
            status_icon,
            result['project'],
            result['status'],
            result['status_info']
        ])
    
    # Print table
    headers = ["", "Project", "Status", "Details"]
    print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    # Summary counts
    status_counts = {}
    for result in results:
        status = result['status']
        status_counts[status] = status_counts.get(status, 0) + 1
    
    print(f"\n📊 Summary: {status_counts.get('COMPLETED', 0)} completed, {status_counts.get('IN_PROGRESS', 0)} in progress, {status_counts.get('NOT_STARTED', 0)} not started")
    
    # Storage check
    print("\n💾 STORAGE STATUS")
    print("=" * 30)
    storage_info = get_storage_info()
    
    if 'error' in storage_info:
        print(f"❌ {storage_info['error']}")
    else:
        print(f"📁 Total Disk Space: {storage_info['total_space']}")
        print(f"💿 Used Space: {storage_info['used_space']} ({storage_info['usage_percent']})")
        print(f"🆓 Available Space: {storage_info['available_space']}")
        print(f"📦 Exported Data Size: {storage_info['export_size']} ({storage_info['export_file_count']:,} files)")
        
        # Warning if space is getting low
        usage_percent = int(storage_info['usage_percent'].rstrip('%'))
        if usage_percent > 90:
            print("⚠️  WARNING: Disk space is critically low!")
        elif usage_percent > 80:
            print("⚠️  WARNING: Disk space is getting low!")
        else:
            print("✅ Disk space is adequate")

if __name__ == "__main__":
    main()
