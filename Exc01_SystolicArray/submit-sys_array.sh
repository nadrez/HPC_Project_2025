#!/bin/bash
#SBATCH --job-name=systolic_array
#SBATCH --time=00:02:00
#SBATCH --ntasks=64
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mail-user=s345728@studenti.polito.it
#SBATCH --mail-type=end
#SBATCH --output=/dev/null


module purge
module load gcc
module load openmpi

mpicc sys_array.c -o sys_array -lm

# Set matrix size
N=2000


OUTFILE="slurm-${SLURM_JOB_ID}-N${N}-nodes${SLURM_JOB_NUM_NODES}-P${SLURM_NTASKS}.out"
exec > "$OUTFILE" 2>&1  

# Input and output file absolute paths
INPUT_A="/home/hpc_2025_group_10/Reza/HPC_Project/Exc01_SystolicArray/Input_Matrices/A_${N}.csv"
INPUT_B="/home/hpc_2025_group_10/Reza/HPC_Project/Exc01_SystolicArray/Input_Matrices/B_${N}.csv"
OUTPUT_C="/home/hpc_2025_group_10/Reza/HPC_Project/Exc01_SystolicArray/Output_Matrices/output_C_N${N}_Nodes${SLURM_JOB_NUM_NODES}_P${SLURM_NTASKS}.csv"


# Run the program with correct arguments
mpirun --bind-to none -np $SLURM_NTASKS ./sys_array "$INPUT_A" "$INPUT_B" "$OUTPUT_C" "$N"
#srun --mpi=openmpi ./sys_array "$INPUT_A" "$INPUT_B" "$OUTPUT_C" "$N"
