#!/bin/bash
# O2: colour map + virtual microscope on GPU, as a job array over a slide list (resumable: finished slides are skipped).
#   sbatch --array=0-19%8 slurm/o2_render_vm.sh maps/scanner_A.json lists/scanner_A.txt out/scanner_A
# Each array task renders every N-th slide (N = array size). Typical: ~0.6 s/Mpx on one GPU.
#SBATCH -J vm-render
#SBATCH -p gpu
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 0-12:00
#SBATCH -o logs/%x_%A_%a.out
set -euo pipefail
source "${VM_ENV:-$SLURM_SUBMIT_DIR/slurm/o2_env.sh}"
MAP=$1; LIST=$2; OUT=$3
vmicroscope render --mode vm --map "$MAP" --input-list "$LIST" --output-dir "$OUT"
