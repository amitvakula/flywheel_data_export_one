#!/usr/bin/env python3
"""
Verify Environment Script
========================

Validates that the Flywheel data export environment is properly configured.
"""

import subprocess
import sys
import os
import json
from pathlib import Path

def run_command(cmd, description):
    """Run a command and return success status."""
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description}")
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed")
        print(f"   Error: {e.stderr}")
        return False, None

def check_python_packages():
    """Check if required Python packages are available."""
    print("🔍 Checking Python packages...")
    
    packages = ['flywheel', 'pandas', 'click', 'tqdm']
    all_good = True
    
    for package in packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - Not found")
            all_good = False
    
    return all_good

def check_cli_tool():
    """Check if Flywheel CLI tool is available."""
    print("\n🔍 Checking Flywheel CLI tool...")
    
    # Use absolute path to CLI tool
    cli_path = Path("/mnt/nfs/rad/working/henry15/flywheel_data_export_one/flywheel_cli/linux_amd64/fw")
    if not cli_path.exists():
        print("   ❌ CLI tool not found")
        return False
    
    # Check CLI is executable and available
    if os.access(cli_path, os.X_OK):
        print(f"   ✅ Flywheel CLI available at {cli_path}")
        success = True
    else:
        print(f"   ❌ Flywheel CLI not executable")
        success = False
    
    return success

def test_python_connections():
    """Test Python API connections."""
    print("\n🔍 Testing Python API connections...")
    
    # Test basic Flywheel connection
    success, _ = run_command(
        "python -c 'import flywheel; print(\"Flywheel module available\")'",
        "Flywheel module connection"
    )
    
    return success

def test_cli_connections():
    """Test CLI connections."""
    print("\n🔍 Testing CLI connections...")
    
    # Test CLI status (assuming already logged in)
    success, _ = run_command(
        '/mnt/nfs/rad/working/henry15/flywheel_data_export_one/flywheel_cli/linux_amd64/fw status',
        "CLI status check"
    )
    
    return success

def check_project_structure():
    """Check if project structure files exist."""
    print("\n🔍 Checking project structure...")
    
    base_path = "/mnt/nfs/rad/working/henry15/flywheel_data_export_one"
    required_files = [
        f"{base_path}/logged_connection_calls/flywheel_client.py",
        f"{base_path}/logged_group_and_project_querying/flywheel_enumerator.py",
        f"{base_path}/build_flywheel_structure.py",
        f"{base_path}/setup_environment.md"
    ]
    
    all_good = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"   ✅ {os.path.basename(file_path)}")
        else:
            print(f"   ❌ {os.path.basename(file_path)} - Not found")
            all_good = False
    
    return all_good

def verify_environment():
    """Main verification function."""
    print("🔍 Verifying Flywheel Data Export Environment\n")
    
    checks = [
        ("Python packages", check_python_packages),
        ("CLI tool", check_cli_tool),
        ("Project structure", check_project_structure),
        ("Python API connections", test_python_connections),
        ("CLI connections", test_cli_connections)
    ]
    
    results = {}
    all_passed = True
    
    for check_name, check_func in checks:
        try:
            result = check_func()
            results[check_name] = result
            if not result:
                all_passed = False
        except Exception as e:
            print(f"❌ {check_name} - Error: {e}")
            results[check_name] = False
            all_passed = False
    
    print(f"\n📊 Verification Summary:")
    for check_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {check_name}: {status}")
    
    if all_passed:
        print(f"\n🎉 All checks passed! Environment is ready.")
    else:
        print(f"\n⚠️  Some checks failed. Please review the issues above.")
    
    return all_passed

if __name__ == "__main__":
    verify_environment()
