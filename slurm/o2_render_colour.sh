#!/bin/bash
# O2: colour map only (numba, CPU) as a job array over a slide list (resumable).
#   sbatch --array=0-49%20 slurm/o2_render_colour.sh maps/scanner_A.json lists/scanner_A.txt out/scanner_A_colour
#SBATCH -J vm-colour
#SBATCH -p short
#SBATCH -c 8
#SBATCH --mem=16G
#SBATCH -t 0-04:00
#SBATCH -o logs/%x_%A_%a.out
set -euo pipefail
source "${VM_ENV:-$SLURM_SUBMIT_DIR/slurm/o2_env.sh}"
MAP=$1; LIST=$2; OUT=$3
vmicroscope render --mode colour --map "$MAP" --input-list "$LIST" --output-dir "$OUT"
