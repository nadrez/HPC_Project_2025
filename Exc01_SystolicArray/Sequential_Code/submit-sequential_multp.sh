#!/bin/bash
#SBATCH --job-name=seq_multp
#SBATCH --time=00:10:00
#SBATCH --tasks=1
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH --mail-user=s345728@studenti.polito.it
#SBATCH --mail-type=end
#SBATCH --output=/dev/null

module load gcc

gcc -o sequential_multp sequential_multp.c -lm

# Set matrix size
N=2000

OUTFILE="slurm-${SLURM_JOB_ID}-N${N}-sequential.out"
exec > "$OUTFILE" 2>&1  

# Input and output file paths
INPUT_A="Inputs/A_${N}.csv"
INPUT_B="Inputs/B_${N}.csv"
OUTPUT_C="Outputs/output_C_N${N}_Sequential.csv"

# Run the program with correct arguments
./sequential_multp "$INPUT_A" "$INPUT_B" "$OUTPUT_C" "$N"
