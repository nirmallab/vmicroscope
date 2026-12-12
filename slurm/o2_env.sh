# Sourced by the O2 job scripts. Edit the module / env names to your setup (`module spider miniconda3`).
module load miniconda3 2>/dev/null || true
eval "$(conda shell.bash hook)"
conda activate vmicroscope
export VMICROSCOPE_WEIGHTS=${VMICROSCOPE_WEIGHTS:-$HOME/.cache/vmicroscope/weights}   # `vmicroscope download-weights`
export NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-$HOME/.cache/numba}   # compiled kernels are reused across jobs
export NUMBA_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
mkdir -p logs "$NUMBA_CACHE_DIR"
