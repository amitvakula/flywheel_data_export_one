# Flywheel Data Export Environment Setup

## Quick Setup

**Option 1: Automated Setup (Recommended)**
```bash
source setup_environment.sh
```

**Option 2: Manual Setup**
1. **Load Anaconda module:**
   ```bash
   module load SCS/anaconda/anaconda3-2024.02
   ```

2. **Activate conda environment:**
   ```bash
   conda activate mspacman
   ```

3. **Verify Python packages:**
   ```bash
   python -c "import flywheel, pandas, click, tqdm; print('All packages available')"
   ```

4. **Check CLI tool:**
   ```bash
   ls -la flywheel_cli/linux_amd64/fw
   ```

## API Keys

- **Production:** `ucsf.flywheel.io:djEHrlKq4YZB5__ESsEEbA_Tzp82fBZx03p_gGZwaeueoCU40cmyE-Tug`
- **Beta:** `ucsfbeta.flywheel.io:djEO1CvU-XqnzaNJDSKgqbDea_5B0EPcpcD4QOssril2BOjNDKTZtKZrQ`

## Verification

Run the verification script to check everything is working:
```bash
python verify_environment.py
```

## Notes

- The setup script must be **sourced** (not executed) to properly activate the conda environment
- Use `source setup_environment.sh` instead of `./setup_environment.sh`
- The verification script will test all components including API connections to both Flywheel instances
