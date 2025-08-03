#include <fstream>
#include <iostream>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <time.h>
#include <cuda_runtime.h>


__global__ void Manipulation(int* input_matrix, int* output_matrix, int* w_matrix, int Rows, int Cols)
{
	// Define the 2d indexes
    int row = blockIdx.x * blockDim.x + threadIdx.x;
    int col = blockIdx.y * blockDim.y + threadIdx.y;
    int rgb = blockIdx.z * blockDim.z + threadIdx.z;
    int weighted_average=0;
    int pixel_value=0;
    
    if (row >= Rows || col >= Cols || row==0 || col==0 || rgb >=3){
        return;
    } 
    else{
        int mem_block=Cols*3*row + col*3 + rgb;
        for (int inner_i=-1; inner_i<=1; inner_i++) {
            for (int inner_j=-1; inner_j<=1; inner_j++) {
                int inner_block=mem_block + (inner_i*Cols*3 + inner_j*3); 
                weighted_average+=w_matrix[(inner_i+1)*3 + inner_j+1]*input_matrix[inner_block];
            }
        }
        pixel_value=(weighted_average+9)/18; //the +9 performs a basic math.round
        output_matrix[mem_block]=pixel_value;
    }
}
typedef struct{  
  double free_mem;    
  double tot_mem;       
} memory_data;
int* alloc_3d_matrix(int dim1, int dim2);
void free_3d_matrix(int* matrix3d);
memory_data checkGpuMem();


int main(){
    clock_t start=0, end=0, start_cuda, end_cuda, start_parallel, end_parallel;
    double total_time, cuda_time, parallel_time;
    const char input_directory [60] = "./images/reference/" ;
    const char output_directory [60] = "./images/reference_out/" ;
    const char image_name [60] = "heart_shaped_island" ;
    /*climate_change forests_cloudy_sky harbor_bay_sunset heart_shaped_island Lake_forest
        Planet_earth Winding_road
    */
    char shape_file_name [60], binary_image_filename [60], output_bin_image_filename[60];
    int shape_iterator=-1;
    int shape [2]={0,0};
    memory_data gpu_mem_data_before, gpu_mem_data_during, gpu_mem_data_after;


    start=clock();
    /*open image shape file, read the 2 shapes and convert them to integer, close file*/
    /*################################################################################*/
    strcpy(shape_file_name, input_directory);
    strcat(shape_file_name, image_name);
    strcat(shape_file_name,"_shape.txt"); //build shape file name
    FILE* shape_file = fopen(shape_file_name,"r");
    if (shape_file == nullptr) {
        printf("The file is not opened(1).");
        return 1;
    }
    //
    do
    {
        // read file character by character until eof
        int character = fgetc(shape_file);

        // Check if the character is a number, and if it is read all consecutive digits
        if (character >= 48 && character <= 57) shape_iterator++;
        while (character >= 48 && character <= 57)
        {
            //for consecutive numbers, gradually build the integer
            shape[shape_iterator]=shape[shape_iterator]*10 + (character - 48);
            character = fgetc(shape_file);
        }
        // Checking for end of file
        if (feof(shape_file))
            break ;
    }while(true);
    fclose(shape_file);
    printf("the shape is %d x %d\n", shape[0], shape[1]);
    /*################################################################################*/
    
    
    /*open image binary file and build the matrix of the pixels of the image*/
    /*################################################################################*/
    strcpy(binary_image_filename, input_directory);
    strcat(binary_image_filename, image_name);
    strcat(binary_image_filename,".bin"); //build binary file name
    FILE* input_file = fopen(binary_image_filename,"rb");
    if (input_file == nullptr) {
        printf("The file is not opened (2).");
        return 1;
    }
    //declare matrix and fill it from binary file values
    int* image_matrix;
    image_matrix=alloc_3d_matrix(shape[0], shape[1]);
    for (int i=0; i<shape[0]; i++) {
        for (int j=0; j<shape[1]; j++) {
            int mem_block=i*shape[1]*3 + j*3;
            fread(&image_matrix[mem_block], 1, 1, input_file);
            fread(&image_matrix[mem_block+1], 1, 1, input_file);
            fread(&image_matrix[mem_block+2], 1, 1, input_file);
        }
    }
    fclose(input_file);
    /*################################################################################*/
    
    
    /*declare a new matrix, perform the calculation on the previous matrix
     *and save the results inside the new matrix*/
    /*################################################################################*/
    int* image_manip_matrix;
    image_manip_matrix=alloc_3d_matrix(shape[0], shape[1]);
    int weight_matrix[9]={1,2,1,3,4,3,1,2,1};
    //perform the calculation
    
    /*#################################################################################
    ###################################################################################
                    CUDA PART
    ###################################################################################
    ###################################################################################*/
    gpu_mem_data_before=checkGpuMem();
    start_cuda=clock();
    int *d_input, *d_output, *d_w;
    int matrix_dim=shape[0]*shape[1]*3;
    cudaMalloc((void**)&d_input, matrix_dim*sizeof(int));
    cudaMalloc((void**)&d_output, matrix_dim*sizeof(int));
    cudaMalloc((void**)&d_w, 9*sizeof(int));

    cudaMemcpy(d_input, image_matrix, matrix_dim*sizeof(int), cudaMemcpyHostToDevice);
    cudaMemcpy(d_w, weight_matrix, 9*sizeof(int), cudaMemcpyHostToDevice);

    dim3 blockDim(32, 8, 1);
    dim3 gridDim((shape[0] + blockDim.x - 1) / blockDim.x, (shape[1] + blockDim.y - 1) / blockDim.y,3);
    start_parallel=clock();
    Manipulation<<<gridDim, blockDim>>>(d_input, d_output, d_w, shape[0], shape[1]);
    end_parallel=clock();
    gpu_mem_data_during=checkGpuMem();
    cudaMemcpy(image_manip_matrix, d_output, matrix_dim*sizeof(int), cudaMemcpyDeviceToHost);
    /*#################################################################################
    ###################################################################################
                    CUDA PART  END
    ###################################################################################
    ###################################################################################*/
    
    free_3d_matrix(image_matrix);
    
    /*open manipped image binary file and save pixel by pixel*/
    /*################################################################################*/
    strcpy(output_bin_image_filename, output_directory);
    strcat(output_bin_image_filename, image_name);
    strcat(output_bin_image_filename,"_reworked.bin"); //build binary file name
    FILE* output_file = fopen(output_bin_image_filename,"wb");
    //write to file!
    for (int i=0; i<shape[0]; i++) {
        for (int j=0; j<shape[1]; j++) {
            int mem_block=shape[1]*3*i + j*3;
            for (int color=0; color<3; color++) {
                fwrite(&image_manip_matrix[mem_block + color],1,1,output_file);
            }
        }
    }
    fclose(output_file);
    cudaFree(d_input);
    cudaFree(d_output);
    cudaFree(d_w);
    end_cuda=clock();
    gpu_mem_data_after=checkGpuMem();
    free_3d_matrix(image_manip_matrix);
    /*################################################################################*/

    /*save metadata on the execution of this program
    /*################################################################################*/
    end=clock();
    total_time = ((double) (end - start)) / CLOCKS_PER_SEC;
    cuda_time = ((double) (end_cuda - start_cuda)) / CLOCKS_PER_SEC;
    parallel_time = ((double) (end_parallel - start_parallel)) / CLOCKS_PER_SEC;
    strcpy(output_bin_image_filename, output_directory);
    strcat(output_bin_image_filename, image_name);
    strcat(output_bin_image_filename,"_metadata.txt"); 
    FILE* metadata_file = fopen(output_bin_image_filename,"w");
    fprintf(metadata_file, "tot time = %f \n",total_time);
    fprintf(metadata_file, "cuda time = %f \n",cuda_time);
    fprintf(metadata_file, "parallel time = %f \n",parallel_time);
    fprintf(metadata_file, "free mem = MB, total mem = MB, used mem = MB");
    fprintf(metadata_file, "before: %f %f %f",gpu_mem_data_before.free_mem,gpu_mem_data_before.tot_mem,gpu_mem_data_before.tot_mem-gpu_mem_data_before.free_mem);
    fprintf(metadata_file, "during: %f %f %f",gpu_mem_data_during.free_mem,gpu_mem_data_during.tot_mem,gpu_mem_data_during.tot_mem-gpu_mem_data_during.free_mem);
    fprintf(metadata_file, " after: %f %f %f",gpu_mem_data_after.free_mem,gpu_mem_data_after.tot_mem,gpu_mem_data_after.tot_mem-gpu_mem_data_after.free_mem);
    fclose(metadata_file);
    /*################################################################################*/
    return 0;
}

int* alloc_3d_matrix(int dim1, int dim2) {
    int* matrix3d;

    int array_size=0;
    array_size=dim1*dim2*3;
    matrix3d = (int*)calloc(array_size,sizeof(int));
    return matrix3d;
}

void free_3d_matrix(int *matrix3d) {
    if (matrix3d == nullptr) return;
    else {
        free(matrix3d);
    }
}

memory_data checkGpuMem()
{
    size_t free_t, total_t;
    memory_data mem_usage;
    cudaMemGetInfo(&free_t, &total_t);
    free_t= free_t/1048576;
    total_t= total_t/1048576;
    mem_usage.free_mem=free_t;
    mem_usage.tot_mem=total_t;
    return mem_usage;
}