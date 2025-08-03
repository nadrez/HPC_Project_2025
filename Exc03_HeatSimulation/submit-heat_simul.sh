#!/bin/bash
#SBATCH -J OpenMP-heat-simul
#SBATCH -t 0:10:00
#SBATCH -n 1
#SBATCH -N 1
#SBATCH -c 96
#SBATCH --mail-user=s345728@studenti.polito.it
#SBATCH --mail-type=end
export OMP_NUM_THREADS=96
/home/hpc_2025_group_10/Reza/HPC_Project/Exc03_HeatSimulation/heat_simul
 






