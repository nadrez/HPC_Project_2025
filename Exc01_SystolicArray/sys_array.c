#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
// Macro to calculate 1D index from 2D coordinates
#define IDX(i,j,ld) ((i)*(ld)+(j))



double* read_csv(const char* fname, int N) {
    FILE* f = fopen(fname, "r");
    if (!f) return NULL;
    double* M = malloc(sizeof(double)*N*N);
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            fscanf(f, "%lf,", &M[IDX(i,j,N)]);
    fclose(f);
    return M;
}

void write_csv(const char* fname, double* M, int N) {
    FILE* f = fopen(fname, "w");
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            fprintf(f, "%.12lf", M[IDX(i,j,N)]);
            if (j != N-1) fprintf(f, ",");
        }
        fprintf(f, "\n");
    }
    fclose(f);
}

void extract_block(double* M, double* block, int N, int bs, int r_off, int c_off) {
    for (int i = 0; i < bs; i++)
        memcpy(&block[i * bs], &M[IDX(r_off + i, c_off, N)], bs * sizeof(double));
}

void insert_block(double* M, double* block, int N, int bs, int r_off, int c_off) {
    for (int i = 0; i < bs; i++)
        memcpy(&M[IDX(r_off + i, c_off, N)], &block[i * bs], bs * sizeof(double));
}

void mul_add(double* A, double* B, double* C, int bs) {
    for (int i = 0; i < bs; i++)
        for (int j = 0; j < bs; j++) {
            double sum = C[IDX(i,j,bs)];
            for (int k = 0; k < bs; k++)
                sum += A[IDX(i,k,bs)] * B[IDX(k,j,bs)];
            C[IDX(i,j,bs)] = sum;
        }
}

int main(int argc, char** argv) {

    int rank, size;
    double start_time;
    
    MPI_Init(&argc, &argv);                //Initialization of MPI environment
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);  //Setting the number of Processes(size) and rank of each process
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (argc != 5) {
        if (rank == 0)
            printf("Wrong number of arguments", argv[0]);
        MPI_Finalize();
        return 1;
    }

    const char* file_A = argv[1];
    const char* file_B = argv[2];
    const char* file_C = argv[3];
    int N = atoi(argv[4]);          // Setting the Matrix dimension
    int P = (int)sqrt(size);        // Setting the Process grid dimension

    if (P*P != size || N % P != 0) {
        if (rank == 0)
            printf("Error: N=%d must be divisible by sqrt(size=%d) = %d \n", N, size, P);
        MPI_Finalize();
        return 1;
    }

    const int bs = N / P;      // Sub-Blocks dimension
    const int row = rank / P;  // Row_Index of each PE
    const int col = rank % P;  // Column_Index of each PE

    double* A_storage = NULL;  // Buffers for first distribution of A and B block by ROOT to First row and column PEs
    double* B_storage = NULL;

    // Rank 0 reads data and distriutes necessary strips to edge processes.
    if (rank == 0) {
        double* A = read_csv(file_A, N);
        double* B = read_csv(file_B, N);
        double* tmp_strip = malloc(P * bs * bs * sizeof(double)); // tmp array is used to save A row blocks and B column blocks from Root to edge PEs
        start_time = MPI_Wtime();

        // Send A strips to the first column processes
        for (int i = 1; i < P; i++) {
            for (int k = 0; k < P; k++) {
                extract_block(A, &tmp_strip[k*bs*bs], N, bs, i*bs, k*bs);
            }
            MPI_Send(tmp_strip, P*bs*bs, MPI_DOUBLE, i*P, 0, MPI_COMM_WORLD);   // Sending A row blocks to all first column PEs
        }

        // Send B strips to the first row processes
        for (int j = 1; j < P; j++) {
            for (int k = 0; k < P; k++) {
                extract_block(B, &tmp_strip[k*bs*bs], N, bs, k*bs, j*bs);
            }
            MPI_Send(tmp_strip, P*bs*bs, MPI_DOUBLE, j, 1, MPI_COMM_WORLD);     // Sending B column blocks to all fisrt row PEs
        }  

        // Rank 0 keeps its own storage
        A_storage = malloc(P * bs * bs * sizeof(double));
        B_storage = malloc(P * bs * bs * sizeof(double));
        for (int k = 0; k < P; k++) {
            extract_block(A, &A_storage[k * bs * bs], N, bs, 0, k*bs);
            extract_block(B, &B_storage[k * bs * bs], N, bs, k*bs, 0);
        }

        free(A); free(B); free(tmp_strip);
    } else {
        // Edge processes receive their strips
        if (col == 0) { // First column processes receive A row blocks with tag 0
            A_storage = malloc(P * bs * bs * sizeof(double));
            MPI_Recv(A_storage, P*bs*bs, MPI_DOUBLE, 0, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        }
        if (row == 0) { // First row processes receive B column blocks with tag 1
            B_storage = malloc(P * bs * bs * sizeof(double));
            MPI_Recv(B_storage, P*bs*bs, MPI_DOUBLE, 0, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        }
    }

    MPI_Barrier(MPI_COMM_WORLD); // Ensure all PEs done to this stage ( synchronization )
    
    // =========================================================================
    //                              SYSTOLIC LOOP
    // =========================================================================

    // Determining neighbor ranks. Using MPI_PROC_NULL for boundaries
    int left_PE  = (col > 0) ? rank - 1 : MPI_PROC_NULL;
    int right_PE = (col < P-1) ? rank + 1 : MPI_PROC_NULL;
    int top_PE   = (row > 0) ? rank - P : MPI_PROC_NULL;
    int down_PE  = (row < P-1) ? rank + P : MPI_PROC_NULL;
    
    // Creating two buffers for A and B to enable pointer swapping (double buffering)
    double* A_buffers[2];
    double* B_buffers[2];
    A_buffers[0] = calloc(bs * bs, sizeof(double));
    A_buffers[1] = calloc(bs * bs, sizeof(double));
    B_buffers[0] = calloc(bs * bs, sizeof(double));
    B_buffers[1] = calloc(bs * bs, sizeof(double));
    double* C_block = calloc(bs * bs, sizeof(double));

    MPI_Request reqs[4];

    int curr =0;  // Buffer indices for pointer swapping
    int next = 1; 
    const int steps = 3*P -2;
    for (int s = 0; s< teps; ++s) {
        
        // Getting data for the current step at the edge PEs
        // For example PE(0,0) will load A row block from its storage into A_buffer for s=0 and s=1 if P=2
        int k_A = s- row;
        if (col == 0 && k_A>= 0 && k_A< P) {
            memcpy(A_buffers[curr], &A_storage[k_A*bs*bs], bs * bs * sizeof(double));
        }
        int k_B = s-col;
        if (row == 0 && k_B>=0 && k_B< P) {
            memcpy(B_buffers[curr], &B_storage[k_B*bs*bs], bs * bs * sizeof(double));
        }

        // NON-BLOCKING SENDS/RECEIVES
        // We send the CURRENT buffer and receive into the NEXT buffer.
        MPI_Isend(A_buffers[curr], bs*bs, MPI_DOUBLE, right_PE, s, MPI_COMM_WORLD, &reqs[0]);
        MPI_Isend(B_buffers[curr], bs*bs, MPI_DOUBLE, down_PE,  s, MPI_COMM_WORLD, &reqs[1]);
        MPI_Irecv(A_buffers[next], bs*bs, MPI_DOUBLE, left_PE,  s, MPI_COMM_WORLD, &reqs[2]);
        MPI_Irecv(B_buffers[next], bs*bs, MPI_DOUBLE, top_PE,   s, MPI_COMM_WORLD, &reqs[3]);

        // COMPUTE using the current buffers
        int k_comp =s -row-col;
        if (k_comp >=0 && k_comp< P) {
            mul_add(A_buffers[curr], B_buffers[curr], C_block, bs);
            //printf("STEP %d : PE(%d,%d) [rank %d] computed %d stage \n", s,row,col,rank ,k_comp);
            //fflush(stdout);
        }

        // WAIT for communication to complete ( all 4 requests buzz )
        MPI_Waitall(4, reqs, MPI_STATUSES_IGNORE);

        // Swapping buffer pointers for next step
        curr = 1-curr;
        next = 1-next;
    }

    // Gather results at rank 0
    double* gathered_C = NULL;
    if (rank == 0) {
        gathered_C = malloc(size * bs * bs * sizeof(double));
    }
    MPI_Gather(C_block, bs*bs, MPI_DOUBLE, gathered_C, bs*bs, MPI_DOUBLE, 0, MPI_COMM_WORLD); // All PEs except the root send their calculated C block to root




    // Rank 0 assembles, verifies, and writes the final matrix
    if (rank == 0) {
         double* C_final = calloc(N*N, sizeof(double));
         for (int p = 0; p < size; p++) {
             insert_block(C_final, &gathered_C[p*bs*bs], N, bs, (p/P)*bs, (p%P)*bs);
         }
        
         double end_time = MPI_Wtime();
         // Validating the MPI result by comparing it to Sequential result already available in the directory , if MATCH , we will write it to the output file
         char seq_file[256];
         snprintf(seq_file, sizeof(seq_file), "Output_Matrices/output_C_N%d_Sequential.csv", N);
         double* seq = read_csv(seq_file, N);
         int mismatch = 0;
         for (int i = 0; i < N*N; i++) {
            if (fabs(C_final[i] - seq[i]) > 1e-6) {
               printf("Mismatch at %d: MPI=%.10f, Seq=%.10f\n", i, C_final[i], seq[i]);
               mismatch = 1;
                break;
            }
         }
         
         if (!mismatch) {
             printf("Result correct: MPI result matches sequential output.\n");
             printf("multiplication completed for N = %d and P = %d\n", N, size);
             printf("Execution time: %f seconds\n", end_time - start_time);
             write_csv(file_C, C_final, N);
         } else {
             printf("Result DOES NOT Matches.\n");
         }
         
         free(seq);
         free(C_final);
         free(gathered_C);
    }
    
    // Final clean up
    free(A_buffers[0]); free(A_buffers[1]);
    free(B_buffers[0]); free(B_buffers[1]);
    free(C_block);
    if (A_storage) free(A_storage);
    if (B_storage) free(B_storage);

    MPI_Finalize();
    return 0;
}