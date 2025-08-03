#!/bin/bash
#SBATCH --job-name=GPU_saxpy_exercise
#SBATCH --time=1:00:00
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=12GB
#SBATCH --partition=cuda
#SBATCH --mail-type=ALL
#SBATCH --mail-user=s332970@studenti.polito.it
#SBATCH --output=GPU_exercise.log


# ************************************************
# command to launch the job in the scheduler:
# sbatch launcher.sbatch

# Command to check the job status:
# squeue -u your_user
# ************************************************

# load cuda module
module load nvidia/cudasdk/10.1

nvidia-smi

g++ image_manippulator_seq.cpp -o seq_image_m.o
./seq_image_m.o

#nsys profile -o output_report ./image_m.o

# ncu -o kernel_profile ./image_m.o



# Copia dei file da storage HOME a storage locale del nodo

#cp -r /home/myusername/data $TMPDIR/data

# myexecutable -in $TMPDIR/data -out $TMPDIR/results

# Copia dei risultati qualora generati nella cartella temporanea
#cp -r $TMPDIR/results /home/myusername/results