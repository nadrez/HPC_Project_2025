# Problem 01 – Systolic Array Matrix Multiplication

This program implements parallel matrix multiplication using a systolic array approach with MPI in C. It includes tools to generate input matrices, perform parallel computation, and validate results against a sequential implementation.

## Overview

- Written in C with MPI (OpenMPI).
- Validates correctness by comparing with a sequential matrix multiplication.
- Supports any square number of processes (e.g. 4, 9, 16 ...), assuming matrix size `N` is divisible by `sqrt(P)`.

## How to Use

1. Generate Matrices (Python):
   python3 gen_matrices.py N input/A.csv input/B.csv

2. To compile & run the program using SLURM, Submit the job script with:
   sbatch sys_array.sh

4. The script will run with MPI and save the output matrix CSV to the output folder.

#################################################################################################################

# Problem 02 – Multi-dimensional Data Processing


This program implements parallelization through Cuda of the code that applies a filter w on the pixels of an image. It implements the read and write of an image through 2 python programs with the library OpenCV, and a program in C Language performing the image processing 

## Overview

- Written in Python and in C with Cuda.
- Applies the image processing and then re-assembling of the image for visual comparison with the original image
- Supports any image size and allows easy image fragmentation in case of memory constraints

## How to Use

1. Run the image_read python code on the local device to obtain the representation of the image on a binary file.
Change the directory names and image names on the code to run specific images, or run all images of a certain noise level
1.B To also fragment the imge, run the fragments_image_read_code to obtain several binary files storing parts of the image 

2. Upload the binary file(s) and their shape files on the server.

3. On the server the image_manipulation code performs the image processing on one binary file at a time: change directly inside the code the binary file name you wish to process.
3.B. For fragments, simply write the image_name+fragment_number and run the code for each fragment.

4. Download back on the local device the resulting binary files and their metadata 

5. Run the reassemble pyhton code on the local device to reconstruct the jpg image, visualize it and save it.
Change the directory names and image names on the code to run specific images
5.B. Run the fragments-reassemble python code to reconstruct fragmented images.

#################################################################################################################

# Problem 03 - Heat Diffusion Simulation (2D Grid)

This program simulates heat diffusion on a 1024×1024 metal plate grid using two thermal propagation models:

(a) Isotropic model where new cell temperature is the average of four neighbors.
(b) Anisotropic model with weighted horizontal and vertical neighbor influence.

It leverages OpenMP to parallelize computation and allows testing performance impact by varying thread count. The simulation runs for up to 10,000 iterations or until convergence.

## How to use

1. Compile the program with OpenMP support:
   gcc -fopenmp heat_simul.c -o heat_simul

2. To run the program using SLURM, Submit the job script with:
   sbatch heat_simul.sh

3. You can uncomment snapshot function calls to have new images of grid status at appropriate intervals

