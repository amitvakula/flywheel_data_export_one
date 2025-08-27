# Flywheel Data Export Environment Setup

A complete environment setup for exporting data from Flywheel instances using the legacy `fw` CLI.

## Quick Setup

Run the automated setup script:
```tcsh
source setup_environment.sh
```

This script will automatically:
1. Load the Anaconda module
2. Activate the mspacman conda environment
3. Verify all required Python packages are available
4. Add the Flywheel CLI tool to PATH
5. Check that the Flywheel CLI is accessible

## Verification

Run the verification script to check everything is working:
```tcsh
python verify_environment.py
```

This will test:
- ✅ Python packages (flywheel, pandas, click, tqdm, tabulate)
- ✅ Flywheel CLI tool availability and permissions
- ✅ Project structure files
- ✅ CLI login status and site validation

## Important Notes

- **Script Execution**: The setup script must be **sourced** (not executed) to properly activate the conda environment
- **Use**: `source setup_environment.sh` instead of `./setup_environment.sh`
- **Environment**: Designed for tcsh shell with Anaconda module system
- **CLI-based**: Uses legacy `fw` CLI for data export (not Python API)

## Troubleshooting

If you encounter issues:
1. Ensure you're in a tcsh shell
2. Run the verification script to identify specific issues: ```tcsh
   python verify_environment.py
   ```
3. Verify Flywheel CLI login status with `fw status`
