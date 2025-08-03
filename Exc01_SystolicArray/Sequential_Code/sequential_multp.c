#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#define IDX(i, j, n) ((i)*(n)+(j))

double* alloc_matrix(int n) {
    return (double*)malloc(n * n * sizeof(double));
}

void read_matrix_from_csv(const char* filename, double* mat, int n) {
    FILE* fp = fopen(filename, "r");
    if (!fp) {
        perror("error opening input file");
        exit(1);
    }
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            if (fscanf(fp, "%lf,", &mat[IDX(i, j, n)]) != 1) {
                fprintf(stderr, "error reading input file %s\n", filename);
                fclose(fp);
                exit(1);
            }
        }
    }
    fclose(fp);
}

void write_matrix_to_csv(const char* filename, double* mat, int n) {
    FILE* fp = fopen(filename, "w");
    if (!fp) {
        perror("error opening output file");
        exit(1);
    }
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            fprintf(fp, "%.12lf%s", mat[IDX(i, j, n)], (j == n - 1) ? "\n" : ",");
        }
    }
    fclose(fp);
}

void sequential_multiplication(double* A, double* B, double* C, int N) {
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            double sum = 0.0;
            for (int k = 0; k < N; k++)
                sum += A[IDX(i, k, N)] * B[IDX(k, j, N)];
            C[IDX(i, j, N)] = sum;
        }
}

int main(int argc, char** argv) {
    if (argc != 5) {
        fprintf(stderr, "wrong number of arguments !", argv[0]);
        return 1;
    }

    const char* file_A = argv[1];
    const char* file_B = argv[2];
    const char* file_C = argv[3];
    int N = atoi(argv[4]);

    double* A = alloc_matrix(N);
    double* B = alloc_matrix(N);
    double* C = alloc_matrix(N);

    read_matrix_from_csv(file_A, A, N);
    read_matrix_from_csv(file_B, B, N);

    double start_time = (double)clock() / CLOCKS_PER_SEC;
    sequential_multiplication(A, B, C, N);
    double end_time = (double)clock() / CLOCKS_PER_SEC;

    write_matrix_to_csv(file_C, C, N);
    printf("Sequential multiplication time for N=%d: %f seconds\n",N, end_time - start_time);


    free(A);
    free(B);
    free(C);

    return 0;
}
