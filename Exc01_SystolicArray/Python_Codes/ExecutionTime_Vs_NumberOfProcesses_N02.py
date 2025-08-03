import matplotlib.pyplot as plt

# Number of MPI processes used (first entry is the sequential run)
num_processes = [1, 4, 16, 25, 64]

# Execution times in seconds for each matrix size (first value = sequential time)
exec_time_500 = [0.3, 0.12, 0.06, 0.02, None]
exec_time_1000 = [3.3, 1.21, 0.25, 0.19, 0.09]
exec_time_2000 = [31.2, 9.2, 2.41, 1.35, 0.71]

plt.figure(figsize=(10, 6))

# Plot data
plt.plot(num_processes, exec_time_500, marker='o', label='Matrix Size: 500 x 500')
plt.plot(num_processes, exec_time_1000, marker='s', label='Matrix Size: 1000 x 1000')
plt.plot(num_processes, exec_time_2000, marker='^', label='Matrix Size: 2000 x 2000')

# Custom x-axis ticks
custom_labels = ['seq', '4', '16', '25', '64']
plt.xticks(num_processes, custom_labels)

# Log scale y-axis
plt.yscale('log')

# Add annotations for each data point
def annotate_points(x_vals, y_vals):
    for x, y in zip(x_vals, y_vals):
        if y is not None:
            plt.text(x, y * 1.1, f"{y:.2f}", ha='center', va='bottom', fontsize=8)

annotate_points(num_processes, exec_time_500)
annotate_points(num_processes, exec_time_1000)
annotate_points(num_processes, exec_time_2000)

# Titles and labels
plt.title('Execution Time vs Number of MPI Processes on 2 Independent Nodes')
plt.xlabel('MPI Process Count')
plt.ylabel('Execution Time (seconds, log scale)')
plt.grid(True, which='both', linestyle='--', alpha=0.6)
plt.legend()
plt.tight_layout()

plt.savefig("execution_time_vs_processes_N02.png")
plt.show()
