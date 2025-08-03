#include <iostream>
#include <fstream>
#include <stdio.h>
#include <string.h>

int* alloc_3d_matrix(int dim1, int dim2);
void free_3d_matrix(int* matrix3d);


int main(){
    clock_t start=0, end=0, start_calculation=0, end_calculation=0;
    double total_time, cuda_time, parallel_time;
    const char input_directory [60] =  "./images/reference/" ;
    const char output_directory [60] = "./images/reference_out/" ;
    const char image_name [60] = "harbor_bay_sunset" ;
    /*climate_change forests_cloudy_sky harbor_bay_sunset heart_shaped_island Lake_forest
        Planet_earth Winding_road
    */
    char shape_file_name [60], binary_image_filename [60], output_bin_image_filename[60];
    int shape_iterator=-1;
    int shape [2]={0,0};


    start=clock();
    /*open image shape file, read the 2 shapes and convert them to integer, close file*/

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

    /*open image binary file and build the matrix of the pixel of the image*/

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
    /*declare a new matrix, perform the calculation on the previous matrix
     *and save the results inside the new matrix*/
    int* image_manip_matrix;
    image_manip_matrix=alloc_3d_matrix(shape[0], shape[1]);
    int weight_matrix[9]={1,2,1,3,4,3,1,2,1};

    //perform the calculation
    start_calculation=clock();
    for (int i=1; i<shape[0]-1; i++) {
        for (int j=1; j<shape[1]-1; j++) {
            for (int color=0; color<3; color++) {
                int mem_block=shape[1]*3*i + j*3 + color;
                int weighted_average=0;
                int pixel_value=0;
                for (int inner_i=-1; inner_i<=1; inner_i++) {
                    for (int inner_j=-1; inner_j<=1; inner_j++) {
                        int inner_block=mem_block + (inner_i*shape[1]*3 + inner_j*3); 
                        weighted_average+=weight_matrix[((inner_i+1)*3)+inner_j+1]*image_matrix[inner_block];
                    }
                }
                pixel_value=(weighted_average+9)/18; //the +9 performs a basic math.round
                image_manip_matrix[mem_block]=pixel_value;
            }
        }
    }
    end_calculation=clock();
    //I free the first matrix
    free_3d_matrix(image_matrix);
    
    /*open manipped image binary file and save pixel by pixel*/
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
    free_3d_matrix(image_manip_matrix);
    end = clock();
    /*calculates and stores the metadata in a metadata file (.txt)*/
    total_time = ((double) (end - start)) / CLOCKS_PER_SEC;
    cuda_time = ((double) (end_calculation - start_calculation)) / CLOCKS_PER_SEC;
    strcpy(output_bin_image_filename, output_directory);
    strcat(output_bin_image_filename, image_name);
    strcat(output_bin_image_filename,"_metadata.txt"); 
    FILE* metadata_file = fopen(output_bin_image_filename,"w");
    fprintf(metadata_file, "tot time = %f \n",total_time);
    fprintf(metadata_file, "calculation time = %f \n",cuda_time);
    fclose(metadata_file);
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
