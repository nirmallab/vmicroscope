#!/bin/bash
# O2: build the reference target once (GPU for Cellpose), then one map per scanner/batch (CPU is enough).
#   sbatch slurm/o2_build_maps.sh
#SBATCH -J vm-maps
#SBATCH -p gpu
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=32G
#SBATCH -t 0-04:00
#SBATCH -o logs/%x_%j.out
set -euo pipefail
source "${VM_ENV:-$SLURM_SUBMIT_DIR/slurm/o2_env.sh}"  # sbatch copies the script, so locate the env file via the submit dir

# >= 30 clean, diverse reference slides from ONE microscope + stain protocol
vmicroscope target --ref @lists/reference.txt --out maps/reference_target.json
# one pooled map per scanner / batch (>= 30 slides each)
for s in lists/scanner_*.txt; do
  name=$(basename "$s" .txt)
  vmicroscope batch --src "@$s" --target maps/reference_target.json --out "maps/${name}.json"
done
