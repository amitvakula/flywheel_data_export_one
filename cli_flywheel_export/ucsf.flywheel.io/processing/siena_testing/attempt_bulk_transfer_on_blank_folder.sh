#!/bin/bash

# Script: attempt_bulk_transfer_on_blank_folder.sh
# Purpose: Export Flywheel project with comprehensive logging and audit trail
# Usage: ./attempt_bulk_transfer_on_blank_folder.sh [destination_dir]
# Note: This script automatically detects site/group/project from directory structure

set -e  # Exit on any error

# Configuration
DEST_DIR="${1:-./cli_export}"
SCRIPT_NAME="attempt_bulk_transfer_on_blank_folder"

# Auto-detect site, group, and project from directory structure
# Expected structure: .../cli_flywheel_export/SITE/group/project/
CURRENT_DIR=$(pwd)
echo "Current directory: $CURRENT_DIR"

# Extract site from path (look for pattern: .../cli_flywheel_export/SITE/...)
if [[ "$CURRENT_DIR" =~ /cli_flywheel_export/([^/]+)/ ]]; then
    SITE="${BASH_REMATCH[1]}"
    echo "Detected site: $SITE"
else
    echo "ERROR: Could not detect site from path. Expected pattern: .../cli_flywheel_export/SITE/..."
    exit 1
fi

# Extract group and project from current directory
# Current directory should be: .../SITE/group/project/
DIR_PARTS=($(echo "$CURRENT_DIR" | tr '/' ' '))
if [ ${#DIR_PARTS[@]} -ge 2 ]; then
    GROUP="${DIR_PARTS[-2]}"
    PROJECT="${DIR_PARTS[-1]}"
    echo "Detected group: $GROUP"
    echo "Detected project: $PROJECT"
else
    echo "ERROR: Could not detect group/project from path"
    exit 1
fi

# Construct project path
PROJECT_PATH="fw://$GROUP/$PROJECT"
echo "Project path: $PROJECT_PATH"
echo ""

# Generate timestamp for unique log names
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
START_TIME=$(date)

# Create log file names
SYNC_LOG="sync_${GROUP}_${PROJECT}_${TIMESTAMP}.log"
AUDIT_LOG="audit_${GROUP}_${PROJECT}_${TIMESTAMP}.log"

echo "=== Flywheel Bulk Transfer Script ===" | tee -a "$AUDIT_LOG"
echo "Script: $SCRIPT_NAME" | tee -a "$AUDIT_LOG"
echo "Started: $START_TIME" | tee -a "$AUDIT_LOG"
echo "Site: $SITE" | tee -a "$AUDIT_LOG"
echo "Group: $GROUP" | tee -a "$AUDIT_LOG"
echo "Project: $PROJECT" | tee -a "$AUDIT_LOG"
echo "Project Path: $PROJECT_PATH" | tee -a "$AUDIT_LOG"
echo "Destination: $DEST_DIR" | tee -a "$AUDIT_LOG"
echo "Sync Log: $SYNC_LOG" | tee -a "$AUDIT_LOG"
echo "Audit Log: $AUDIT_LOG" | tee -a "$AUDIT_LOG"
echo "" | tee -a "$AUDIT_LOG"

# Pre-execution checks
echo "=== Pre-execution Checks ===" | tee -a "$AUDIT_LOG"
echo "Current directory: $(pwd)" | tee -a "$AUDIT_LOG"
echo "Available disk space:" | tee -a "$AUDIT_LOG"
df -h . | tee -a "$AUDIT_LOG"
echo "" | tee -a "$AUDIT_LOG"

echo "Checking if destination directory exists..." | tee -a "$AUDIT_LOG"
if [ -d "$DEST_DIR" ]; then
    echo "WARNING: Destination directory $DEST_DIR already exists!" | tee -a "$AUDIT_LOG"
    echo "Contents:" | tee -a "$AUDIT_LOG"
    ls -la "$DEST_DIR" | tee -a "$AUDIT_LOG"
    echo "" | tee -a "$AUDIT_LOG"
else
    echo "Destination directory $DEST_DIR does not exist (good for clean export)" | tee -a "$AUDIT_LOG"
    echo "" | tee -a "$AUDIT_LOG"
fi

echo "Checking Flywheel CLI availability..." | tee -a "$AUDIT_LOG"
if command -v fw >/dev/null 2>&1; then
    echo "✓ Flywheel CLI found: $(which fw)" | tee -a "$AUDIT_LOG"
    echo "CLI version:" | tee -a "$AUDIT_LOG"
    fw --version 2>&1 | tee -a "$AUDIT_LOG"
else
    echo "✗ Flywheel CLI not found in PATH!" | tee -a "$AUDIT_LOG"
    exit 1
fi
echo "" | tee -a "$AUDIT_LOG"

# Check Flywheel login status and validate site
echo "Checking Flywheel login status..." | tee -a "$AUDIT_LOG"
LOGIN_STATUS=$(fw status 2>&1)
echo "$LOGIN_STATUS" | tee -a "$AUDIT_LOG"

# Validate that we're logged into the correct site
if echo "$LOGIN_STATUS" | grep -q "$SITE"; then
    echo "✓ Successfully logged into correct site: $SITE" | tee -a "$AUDIT_LOG"
else
    echo "✗ ERROR: Not logged into the correct site!" | tee -a "$AUDIT_LOG"
    echo "Expected site: $SITE" | tee -a "$AUDIT_LOG"
    echo "Current login status shows different site or not logged in" | tee -a "$AUDIT_LOG"
    echo "Please log into the correct site before running this script" | tee -a "$AUDIT_LOG"
    exit 1
fi
echo "" | tee -a "$AUDIT_LOG"

# Execute the sync with timing
echo "=== Starting Sync Operation ===" | tee -a "$AUDIT_LOG"
echo "Command: time fw sync $PROJECT_PATH $DEST_DIR -m" | tee -a "$AUDIT_LOG"
echo "Starting sync at: $(date)" | tee -a "$AUDIT_LOG"
echo "" | tee -a "$AUDIT_LOG"

# Run the sync command with timing and capture output
(time fw sync "$PROJECT_PATH" "$DEST_DIR" -m) 2>&1 | tee "$SYNC_LOG"

# Capture exit status
SYNC_EXIT_CODE=${PIPESTATUS[0]}
END_TIME=$(date)

echo "" | tee -a "$AUDIT_LOG"
echo "=== Sync Operation Complete ===" | tee -a "$AUDIT_LOG"
echo "Ended: $END_TIME" | tee -a "$AUDIT_LOG"
echo "Exit code: $SYNC_EXIT_CODE" | tee -a "$AUDIT_LOG"

if [ $SYNC_EXIT_CODE -eq 0 ]; then
    echo "✓ Sync completed successfully!" | tee -a "$AUDIT_LOG"
else
    echo "✗ Sync failed with exit code $SYNC_EXIT_CODE" | tee -a "$AUDIT_LOG"
fi
echo "" | tee -a "$AUDIT_LOG"

# Post-execution analysis
echo "=== Post-execution Analysis ===" | tee -a "$AUDIT_LOG"

# Check if destination was created
if [ -d "$DEST_DIR" ]; then
    echo "✓ Destination directory created successfully" | tee -a "$AUDIT_LOG"
    
    # Get directory size
    echo "Directory size:" | tee -a "$AUDIT_LOG"
    du -sh "$DEST_DIR" | tee -a "$AUDIT_LOG"
    
    # Count files
    echo "File count:" | tee -a "$AUDIT_LOG"
    find "$DEST_DIR" -type f | wc -l | tee -a "$AUDIT_LOG"
    
    # Show directory structure
    echo "Directory structure:" | tee -a "$AUDIT_LOG"
    find "$DEST_DIR" -type d | head -20 | tee -a "$AUDIT_LOG"
    echo "..." | tee -a "$AUDIT_LOG"
    
    # Show some sample files
    echo "Sample files:" | tee -a "$AUDIT_LOG"
    find "$DEST_DIR" -type f | head -10 | tee -a "$AUDIT_LOG"
    echo "..." | tee -a "$AUDIT_LOG"
    
    # Check for metadata files
    echo "Metadata files count:" | tee -a "$AUDIT_LOG"
    find "$DEST_DIR" -name "*.json" | wc -l | tee -a "$AUDIT_LOG"
    
else
    echo "✗ Destination directory was not created!" | tee -a "$AUDIT_LOG"
fi
echo "" | tee -a "$AUDIT_LOG"

# Analyze sync log
echo "=== Sync Log Analysis ===" | tee -a "$AUDIT_LOG"
if [ -f "$SYNC_LOG" ]; then
    echo "Sync log file size: $(du -h "$SYNC_LOG" | cut -f1)" | tee -a "$AUDIT_LOG"
    echo "Sync log line count: $(wc -l < "$SYNC_LOG")" | tee -a "$AUDIT_LOG"
    
    # Extract timing information
    echo "Timing information from sync log:" | tee -a "$AUDIT_LOG"
    grep -E "(user|system|total)" "$SYNC_LOG" | tee -a "$AUDIT_LOG"
    
    # Count total files processed
    echo "Files processed (from log):" | tee -a "$AUDIT_LOG"
    grep -o "Syncing [0-9]*/[0-9]*" "$SYNC_LOG" | tail -1 | tee -a "$AUDIT_LOG"
    
    # Check for completion
    if grep -q "DONE" "$SYNC_LOG"; then
        echo "✓ Sync log shows completion (DONE messages found)" | tee -a "$AUDIT_LOG"
    else
        echo "✗ Sync log does not show completion" | tee -a "$AUDIT_LOG"
    fi
    
else
    echo "✗ Sync log file not found!" | tee -a "$AUDIT_LOG"
fi
echo "" | tee -a "$AUDIT_LOG"

# Final summary
echo "=== Final Summary ===" | tee -a "$AUDIT_LOG"
echo "Script execution completed at: $(date)" | tee -a "$AUDIT_LOG"
echo "Total execution time: $(($(date +%s) - $(date -d "$START_TIME" +%s))) seconds" | tee -a "$AUDIT_LOG"
echo "Files created:" | tee -a "$AUDIT_LOG"
echo "  - $SYNC_LOG (sync output)" | tee -a "$AUDIT_LOG"
echo "  - $AUDIT_LOG (this audit trail)" | tee -a "$AUDIT_LOG"
if [ -d "$DEST_DIR" ]; then
    echo "  - $DEST_DIR/ (exported data)" | tee -a "$AUDIT_LOG"
fi
echo "" | tee -a "$AUDIT_LOG"

if [ $SYNC_EXIT_CODE -eq 0 ]; then
    echo "🎉 SUCCESS: Flywheel export completed successfully!" | tee -a "$AUDIT_LOG"
    exit 0
else
    echo "❌ FAILURE: Flywheel export failed!" | tee -a "$AUDIT_LOG"
    exit $SYNC_EXIT_CODE
fi
