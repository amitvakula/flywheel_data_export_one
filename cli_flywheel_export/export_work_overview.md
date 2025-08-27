# Flywheel Data Export Workflow Overview

This document outlines the complete workflow for exporting data from Flywheel to local filesystem using the legacy `fw` CLI.

## Overview

The export process involves:
1. **Setup**: Creating project directories and export folders
2. **Deployment**: Copying the export script to each project
3. **Execution**: Running exports in parallel using screen sessions
4. **Monitoring**: Using the audit script to track progress

## 1. Initial Setup and Folder Creation

### Step 1: Create Project Structure
First, we created the directory structure for all Flywheel projects:

```bash
# Navigate to the export directory
cd /mnt/nfs/rad/working/henry15/flywheel_data_export_one/cli_flywheel_export

# Create directories for each project using fw ls
fw ls fw://processing > processing_projects.txt
fw ls fw://henrylab > henrylab_projects.txt
fw ls fw://carlo > carlo_projects.txt
fw ls fw://deepneuro > deepneuro_projects.txt
```

### Step 2: Create Export Folders
For each project, we created the directory structure and `cli_export` folders:

```bash
# Example for processing projects
mkdir -p ucsf.flywheel.io/processing/siena_testing
mkdir -p ucsf.flywheel.io/processing/actual_spi2_complete

# Example for henrylab projects  
mkdir -p ucsf.flywheel.io/henrylab/EPIC
mkdir -p ucsf.flywheel.io/henrylab/EPIC2

# Create cli_export folders for each project
for project in ucsf.flywheel.io/*/*; do
    mkdir -p "$project/cli_export"
done
```

## 2. Export Script Development

### The Core Script: `attempt_bulk_transfer_on_blank_folder.sh`

We developed a robust bash script that:
- **Auto-detects** project details from directory structure
- **Validates** Flywheel login status
- **Executes** `fw sync` with comprehensive logging
- **Provides** detailed audit trail

#### Key Features:
- **Auto-detection**: Extracts site, group, and project from current directory path
- **Site validation**: Verifies CLI is logged into the correct Flywheel site
- **Comprehensive logging**: Creates both sync and audit log files
- **Error handling**: Graceful handling of CLI errors and timeouts
- **Progress tracking**: Detailed timing and completion information

#### Script Deployment:
The script is **identical for all projects** and reads its parameters from the parent directory structure. It must be copied to each project directory:

```bash
# Copy the script to all project directories
for project in ucsf.flywheel.io/*/*; do
    cp attempt_bulk_transfer_on_blank_folder.sh "$project/"
    chmod +x "$project/attempt_bulk_transfer_on_blank_folder.sh"
done
```

#### Script Location:
The script is deployed to each project directory:
```
cli_flywheel_export/
├── attempt_bulk_transfer_on_blank_folder.sh  # Master script
├── ucsf.flywheel.io/
│   ├── processing/
│   │   ├── siena_testing/
│   │   │   ├── attempt_bulk_transfer_on_blank_folder.sh  # Copied here
│   │   │   └── cli_export/
│   │   └── actual_spi2_complete/
│   │       ├── attempt_bulk_transfer_on_blank_folder.sh  # Copied here
│   │       └── cli_export/
│   ├── henrylab/
│   │   ├── EPIC/
│   │   │   ├── attempt_bulk_transfer_on_blank_folder.sh  # Copied here
│   │   │   └── cli_export/
│   │   └── EPIC2/
│   │       ├── attempt_bulk_transfer_on_blank_folder.sh  # Copied here
│   │       └── cli_export/
│   └── ...
```

**Important**: The script auto-detects the project path from its location, so it works identically in any project folder without modification.

## 3. Running Exports

### Method 1: Manual Execution
Navigate to any project directory and run the script:

```bash
cd ucsf.flywheel.io/henrylab/EPIC
./attempt_bulk_transfer_on_blank_folder.sh
```

### Method 2: Serial Execution with Screen
For controlled bulk exports, we use `screen` sessions to run exports one at a time with proper environment setup:

#### Step-by-Step Serial Execution:

**Step 1: Setup Environment**
```bash
# Navigate to the export directory
cd /mnt/nfs/rad/working/henry15/flywheel_data_export_one/cli_flywheel_export

# Source the environment setup script
source /mnt/nfs/rad/working/henry15/flywheel_data_export_one/setup_environment.sh
```

**Step 2: Verify Environment**
```bash
# Check that Flywheel CLI is available
which fw

# Verify login status
fw status
```

**Step 3: Start Export in Screen Session**
```bash
# Create screen session for the export
screen -S project_export
```

**Step 4: In the Screen Session**
```
[aakula@rad-mario cli_flywheel_export]$ cd /mnt/nfs/rad/working/henry15/flywheel_data_export_one/cli_flywheel_export/ucsf.flywheel.io/henrylab/EPIC
[aakula@rad-mario EPIC]$ source /mnt/nfs/rad/working/henry15/flywheel_data_export_one/setup_environment.sh
(mspacman) [aakula@rad-mario EPIC]$ python /mnt/nfs/rad/working/henry15/flywheel_data_export_one/verify_environment.py
(mspacman) [aakula@rad-mario EPIC]$ ./attempt_bulk_transfer_on_blank_folder.sh
```

**Step 5: Detach and Repeat for Other Projects**
```bash
# Detach from session (Ctrl+A, then D)
# Repeat the process for other projects by creating new screen sessions
```

#### Screen Session Management:

**List All Sessions:**
```bash
screen -ls
```

**Attach to Session:**
```bash
screen -r session_name
```

**Detach from Session:**
- Press `Ctrl+A`, then `D`

**Kill a Session:**
```bash
screen -S session_name -X quit
```

**Kill All Sessions:**
```bash
screen -ls | grep Detached | cut -d. -f1 | xargs -I {} screen -S {} -X quit
```

#### Monitoring Multiple Exports:
```bash
# Check status of all exports
python audit_export_status.py

# Monitor specific project logs
tail -f ucsf.flywheel.io/henrylab/EPIC/sync_henrylab_EPIC_*.log

# Check all running screen sessions
screen -ls
```

### Method 3: Batch Execution
For all projects in a group:

```bash
# Example: Start all deepneuro projects
for project in ucsf.flywheel.io/deepneuro/*; do
    project_name=$(basename "$project")
    screen -S "${project_name}_export" -dm bash -c "cd $project && ./attempt_bulk_transfer_on_blank_folder.sh"
done
```

## 4. Monitoring Progress

### The Audit Script: `audit_export_status.py`

We developed a Python script that provides comprehensive status monitoring:

#### Features:
- **Status Detection**: Accurately identifies completed, in-progress, and not-started exports
- **Progress Tracking**: Shows file counts, percentages, and time estimates for running exports
- **Storage Monitoring**: Reports disk space usage and exported data size
- **Pretty Output**: Clean table format with status icons

#### Usage:
```bash
# Run from the cli_flywheel_export directory
cd /mnt/nfs/rad/working/henry15/flywheel_data_export_one/cli_flywheel_export
python audit_export_status.py
```

#### Sample Output:
```
🔍 Flywheel Export Status Audit
==================================================

Found 11 project scripts

+----+---------------------------------------------------+-------------+-----------------------------------------------------------------------+
|    | Project                                           | Status      | Details                                                               |
+====+===================================================+=============+=======================================================================+
| ✅  | ucsf.flywheel.io/processing/siena_testing         | COMPLETED   | Completed at Wed Aug 27 15:41:24 PDT 2025                             |
+----+---------------------------------------------------+-------------+-----------------------------------------------------------------------+
| 🔄  | ucsf.flywheel.io/henrylab/EPIC                    | IN_PROGRESS | In progress: 2176/72122 files (3.0%) - 32m elapsed, ~17.0h remaining  |
+----+---------------------------------------------------+-------------+-----------------------------------------------------------------------+
| ❌  | ucsf.flywheel.io/deepneuro/weil_pilot             | NOT_STARTED | Export directory exists but is empty - not started                    |
+----+---------------------------------------------------+-------------+-----------------------------------------------------------------------+

📊 Summary: 2 completed, 2 in progress, 7 not started

💾 STORAGE STATUS
==============================
📁 Total Disk Space: 3.9T
💿 Used Space: 875G (23%)
🆓 Available Space: 3.0T
📦 Exported Data Size: 22.5 GB (75,034 files)
✅ Disk space is adequate
```

## 5. Log Files and Monitoring

### Log File Types:
1. **Sync Logs**: `sync_GROUP_PROJECT_TIMESTAMP.log`
   - Raw output from `fw sync` command
   - Contains progress updates and transfer rates
   - Used for progress calculation

2. **Audit Logs**: `audit_GROUP_PROJECT_TIMESTAMP.log`
   - Detailed execution trail
   - Environment validation
   - Completion status and timing

### Interpreting Log Files

#### Determining Completion Status

**✅ COMPLETED Export (Audit Log):**
Look for these completion indicators in the audit log:
```
🎉 SUCCESS: Flywheel export completed successfully!
=== Final Summary ===
Script execution completed at: Wed Aug 27 15:41:24 PDT 2025
Total execution time: 80 seconds
```

**✅ COMPLETED Export (Sync Log):**
Look for these completion indicators in the sync log:
```
Syncing 154/154 - DONE
real    1m17.442s
user    1m17.442s
sys     0m0.000s
```

**🔄 IN PROGRESS Export (Audit Log):**
The audit log ends with:
```
=== Starting Sync Operation ===
Command: time fw sync fw://henrylab/EPIC ./cli_export -m
Starting sync at: Wed Aug 27 16:01:04 PDT 2025
```
(No completion message or final summary)

**🔄 IN PROGRESS Export (Sync Log):**
Shows active progress with transfer rates:
```
Syncing 2176/72122 - 44.9 MB/s
Syncing 2177/72122 - 45.1 MB/s
```

**💀 STUCK Export (Sync Log):**
Shows progress but no data transfer:
```
Syncing 992/72122 - 0 bytes/s
Syncing 992/72122 - 0 bytes/s
```

#### Extracting Current Progress

**From Sync Log:**
```bash
# Get the last progress line
tail -1 ucsf.flywheel.io/henrylab/EPIC/sync_henrylab_EPIC_*.log

# Example output:
# Syncing 2176/72122 - 44.9 MB/s
```

**From Audit Log:**
```bash
# Get sync start time
grep "Starting sync at:" ucsf.flywheel.io/henrylab/EPIC/audit_henrylab_EPIC_*.log

# Example output:
# Starting sync at: Wed Aug 27 16:01:04 PDT 2025
```

#### Manual Progress Calculation

**Step 1: Get Current File Count**
```bash
# Extract current/total from sync log
tail -1 sync_henrylab_EPIC_*.log | grep -o 'Syncing [0-9]*/[0-9]*'
# Output: Syncing 2176/72122
```

**Step 2: Calculate Percentage**
```bash
# Using the example above: 2176/72122
# Percentage = (2176 / 72122) * 100 = 3.0%
```

**Step 3: Calculate Time Estimates**
```bash
# Get sync start time from audit log
START_TIME=$(grep "Starting sync at:" audit_henrylab_EPIC_*.log | cut -d':' -f2- | xargs)

# Calculate elapsed time
ELAPSED=$(($(date +%s) - $(date -d "$START_TIME" +%s)))

# Estimate remaining time based on current progress
CURRENT=2176
TOTAL=72122
ELAPSED_SECONDS=$ELAPSED

# Estimated total time = (elapsed / current) * total
ESTIMATED_TOTAL=$((ELAPSED_SECONDS * TOTAL / CURRENT))
REMAINING=$((ESTIMATED_TOTAL - ELAPSED_SECONDS))

echo "Elapsed: ${ELAPSED_SECONDS}s, Remaining: ${REMAINING}s"
```

#### Log File Analysis Commands

**Check if Export is Complete:**
```bash
# Method 1: Check audit log for success message
grep -q "SUCCESS: Flywheel export completed successfully!" audit_*.log && echo "COMPLETED" || echo "NOT COMPLETED"

# Method 2: Check sync log for DONE message
grep -q "DONE" sync_*.log && echo "COMPLETED" || echo "NOT COMPLETED"

# Method 3: Check for timing information (only appears when complete)
grep -q "real.*user.*sys" sync_*.log && echo "COMPLETED" || echo "NOT COMPLETED"
```

**Check if Export is Active:**
```bash
# Look for non-zero transfer rates
tail -5 sync_*.log | grep -v "0 bytes/s" | grep -q "MB/s\|KB/s" && echo "ACTIVE" || echo "STUCK"
```

**Get Current Progress:**
```bash
# Extract current progress line
tail -1 sync_*.log | grep "Syncing [0-9]*/[0-9]*"

# Extract just the numbers
tail -1 sync_*.log | grep -o '[0-9]*/[0-9]*'
```

**Monitor Live Progress:**
```bash
# Watch progress in real-time
tail -f sync_henrylab_EPIC_*.log | grep "Syncing"

# Watch with timestamps
tail -f sync_henrylab_EPIC_*.log | while read line; do
    echo "$(date '+%H:%M:%S') $line"
done
```

#### Common Log Patterns

**Normal Progress:**
```
Syncing 1/72122 - 45.2 MB/s
Syncing 2/72122 - 44.8 MB/s
Syncing 3/72122 - 45.1 MB/s
```

**Completion:**
```
Syncing 72122/72122 - DONE
real    1h23m45s
user    1h23m45s
sys     0m0.000s
```

**Stuck/Error:**
```
Syncing 992/72122 - 0 bytes/s
Syncing 992/72122 - 0 bytes/s
Syncing 992/72122 - 0 bytes/s
```

**Network Issues:**
```
Syncing 1234/72122 - 0 bytes/s
fw: error: connection timeout
Syncing 1234/72122 - 0 bytes/s
```

### Monitoring In-Progress Exports:
```bash
# Check specific project logs
tail -f ucsf.flywheel.io/henrylab/EPIC/sync_henrylab_EPIC_*.log

# Check audit trail
tail -20 ucsf.flywheel.io/henrylab/EPIC/audit_henrylab_EPIC_*.log
```

## 6. Environment Setup

### Required Environment:
- **Flywheel CLI**: Legacy `fw` command installed and configured
- **Python**: For audit script (requires `tabulate` module)
- **Screen**: For parallel execution management
- **Bash**: For script execution

### Environment Setup Script:
```bash
# Run setup script to configure environment
source /mnt/nfs/rad/working/henry15/flywheel_data_export_one/setup_environment.sh
```