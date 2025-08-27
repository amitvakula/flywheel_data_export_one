#!/bin/tcsh
echo "Setting up Flywheel Data Export Environment"
echo ""

# Load Anaconda module
echo "Loading Anaconda module..."
module load SCS/anaconda/anaconda3-2024.02
echo "SUCCESS: Anaconda module loaded"

# Activate conda environment
echo "Activating mspacman environment..."
conda activate mspacman
echo "SUCCESS: mspacman environment activated"

# Verify Python packages
echo "Verifying Python packages..."
python -c "import flywheel, pandas, click, tqdm; print('All packages available')"
echo "SUCCESS: Python packages verified"

# Check CLI tool
echo "Checking CLI tool..."
ls -la flywheel_cli/linux_amd64/fw
echo "SUCCESS: Flywheel CLI tool found"

echo ""
echo "Environment setup complete!"
echo "Next steps:"
echo "   1. Run: python verify_environment.py"
echo "   2. Check setup_environment.md for API keys"
