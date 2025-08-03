#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>
#define a 1     // if case a , a==1
#define N 1024  //frid size
#define Wx 0.3  // wheights for case b diffusion pattern
#define Wy 0.2
#define EARTH_AVG_TEMP 25.0
#define THRESHOLD_L 0.0   // max_temp_diff lower threshold
#define THRESHOLD_H 600.0 // max_temp_diff upper threshold
#define SAMPLING_PERIOD 1000
#define MAX_ITERATION 10000  // maximum number of time iteration for diffusion model



// dynamic allocation of grid matrix
double** allocate_matrix(int n) {
    double** mat = malloc(n * sizeof(double*));
    if (mat == NULL) {
        perror("malloc");
        exit(EXIT_FAILURE);
    }
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < n; i++) {
        mat[i] = malloc(n * sizeof(double));
        if (mat[i] == NULL) {
            perror("malloc");
            exit(EXIT_FAILURE);
        }
    }
    return mat;
}


// free the allocated matric
void free_matrix(double** mat, int n) {
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < n; i++) {
        free(mat[i]);
    } 
    free(mat);
}


// snapshots of grid every sampling_period iterations
void snapshot_of_grid(double** grid,int itr) {
    char filename[128];
    if(a){
      sprintf(filename, "Grid_a_snapshots/snapshot_%04d.txt", itr);
    }else{
      sprintf(filename, "Grid_b_snapshots/snapshot_%04d.txt", itr);  
    }
    
    FILE *f=fopen(filename,"w");
    if(f == NULL) {
      perror("failed to open file");
      exit(1);
    }
    
    for(int i=0;i<N;i++) {
       for(int j=0;j<N;j++) {
          fprintf(f, "%.2f ", grid[i][j]);
       }
       fprintf(f, "\n");
    }

    fclose(f);
}





int main(int argc, char* argv[]){

    int i,j,num_itr=0;
    double max_temp_diff,start,end;
    double** grid = allocate_matrix(N);
    double** next_grid = allocate_matrix(N);
    double** temp;
    
    //initialization of 1024*1024 grid for 2D metal plate
    for(i=0;i<N;i++){
       for(j=0;j<N;j++){
          if(a){
            if(j<N/2){
              grid[i][j]=250.0;
            }else{
              grid[i][j]=EARTH_AVG_TEMP;
            }
          }else{
            if(i>N/4 && i<3*N/4 && j>N/4 && j<3*N/4){
               grid[i][j]=540.0;
            }else{
               grid[i][j]=EARTH_AVG_TEMP;
            }
          }      
       }
    }
    
    start = omp_get_wtime();  // The excution time will start at this line
    
    do{
        // main stage of the algorithm
        // each do iteration correspond to one time step in which heat diffuses as case a or b
        // at each grid cell new value we check if the temperature change is greater than the maximum , if yes , maximum will be updated
        // after the entire new grid is calculated, we updtae the current grid to be used in next time step(do iteration)
        // by parallelising for cycles , each thread will be assigned to a fix number of cycles if schedule is static, if dynamic the faster thread will receive the next cycles and so            on ( since workload of each iteration is almost the same , we use static scheduling )
        
        max_temp_diff=0.0;
        
        #pragma omp parallel for collapse(2) reduction(max:max_temp_diff) schedule(static)
        for(i=0;i<N;i++){
           for(j=0;j<N;j++){
              double up= (i>0)     ? grid[i-1][j] : grid[i][j];
              double down= (i<N-1) ? grid[i+1][j] : grid[i][j];
              double left= (j>0)    ? grid[i][j-1] : grid[i][j];
              double right= (j<N-1) ? grid[i][j+1] : grid[i][j];

              if (a) {
                 next_grid[i][j]= (up+down+left+right)/4.0;
              } else {
                 next_grid[i][j]= Wx*(left+right) + Wy*(up+down);
              }
              
              double d = fabs(next_grid[i][j] - grid[i][j]);
              if (d > max_temp_diff)
                  max_temp_diff = d;
           }   
        }
        
            
        // updating the main grid after each time step
        temp=grid;
        grid=next_grid;
        next_grid=temp;
        
        //take snapshot every sampling_period
        //if (num_itr % SAMPLING_PERIOD == 0) {
        //    snapshot_of_grid(grid,num_itr);
        //}
             
        num_itr++;
    }while(max_temp_diff > THRESHOLD_L && max_temp_diff < THRESHOLD_H && num_itr < MAX_ITERATION);
    
    end = omp_get_wtime();   // The excution time will end at this line
    //snapshot_of_grid(grid,num_itr);
    printf("Simulation time is : %.2f seconds\n",end-start);
    printf("Simulation ended with %d iterations\n",num_itr);
    free_matrix(next_grid,N);
    free_matrix(grid,N); 
    
    return 0; 
}



