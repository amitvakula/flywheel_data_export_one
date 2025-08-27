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
    
    cli_path = Path("flywheel_cli/linux_amd64/fw")
    if not cli_path.exists():
        print("   ❌ CLI tool not found")
        return False
    
    # Check CLI is executable and available
    if os.access("flywheel_cli/linux_amd64/fw", os.X_OK):
        print(f"   📋 Flywheel CLI available")
        success = True
    else:
        print(f"   ❌ Flywheel CLI not executable")
        success = False
    
    return success

def test_python_connections():
    """Test Python API connections."""
    print("\n🔍 Testing Python API connections...")
    
    # Test production connection
    success, _ = run_command(
        "python -c 'from logged_connection_calls.flywheel_client import get_client; client = get_client(\"production\"); print(\"Production connection OK\")'",
        "Production instance connection"
    )
    
    # Test beta connection
    success2, _ = run_command(
        "python -c 'from logged_connection_calls.flywheel_client import get_client; client = get_client(\"beta\"); print(\"Beta connection OK\")'",
        "Beta instance connection"
    )
    
    return success and success2

def test_cli_connections():
    """Test CLI connections."""
    print("\n🔍 Testing CLI connections...")
    
    # Test production CLI login
    success, _ = run_command(
        './flywheel_cli/linux_amd64/fw login "ucsf.flywheel.io:djEHrlKq4YZB5__ESsEEbA_Tzp82fBZx03p_gGZwaeueoCU40cmyE-Tug"',
        "Production CLI login"
    )
    
    if success:
        # Check status
        run_command("./flywheel_cli/linux_amd64/fw status", "CLI status check")
    
    return success

def check_project_structure():
    """Check if project structure files exist."""
    print("\n🔍 Checking project structure...")
    
    required_files = [
        "logged_connection_calls/flywheel_client.py",
        "logged_group_and_project_querying/flywheel_enumerator.py",
        "build_flywheel_structure.py",
        "setup_environment.md"
    ]
    
    all_good = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} - Not found")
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
