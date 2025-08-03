import matplotlib.pyplot as plt

# Number of MPI processes (same for both)
num_processes = [1, 4, 16, 25, 64]
custom_labels = ['seq', '4', '16', '25', '64']

# 1 Node execution times
exec_time_500_1node = [0.3, 0.1, 0.03, 0.02, None]
exec_time_1000_1node = [3.3, 1.17, 0.25, 0.27, 0.08]
exec_time_2000_1node = [31.2, 7.74, 2.51, 1.76, 1.0]

# 2 Nodes execution times
exec_time_500_2node = [0.3, 0.12, 0.06, 0.06, None]
exec_time_1000_2node = [3.3, 1.21, 0.25, 0.19, 0.09]
exec_time_2000_2node = [31.2, 9.2, 2.41, 1.35, 0.71]

plt.figure(figsize=(12, 7))

def annotate_points(x_vals, y_vals, offset=1.1):
    for x, y in zip(x_vals, y_vals):
        if y is not None:
            plt.text(
                x, y * offset, f"{y:.2f}",
                ha='center', va='bottom',
                fontsize=8,
                bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', pad=1)
            )

# Plot 1 Node (solid lines)
plt.plot(num_processes, exec_time_500_1node, marker='o', linestyle='-', label='1 Node - 500 x 500')
plt.plot(num_processes, exec_time_1000_1node, marker='s', linestyle='-', label='1 Node - 1000 x 1000')
plt.plot(num_processes, exec_time_2000_1node, marker='^', linestyle='-', label='1 Node - 2000 x 2000')

# Plot 2 Nodes (dashed lines)
plt.plot(num_processes, exec_time_500_2node, marker='o', linestyle='--', label='2 Nodes - 500 x 500')
plt.plot(num_processes, exec_time_1000_2node, marker='s', linestyle='--', label='2 Nodes - 1000 x 1000')
plt.plot(num_processes, exec_time_2000_2node, marker='^', linestyle='--', label='2 Nodes - 2000 x 2000')

# Annotations
annotate_points(num_processes, exec_time_500_1node)
annotate_points(num_processes, exec_time_1000_1node)
annotate_points(num_processes, exec_time_2000_1node)

annotate_points(num_processes, exec_time_500_2node, offset=0.9)
annotate_points(num_processes, exec_time_1000_2node, offset=0.9)
annotate_points(num_processes, exec_time_2000_2node, offset=0.9)

# Custom x-axis ticks with 'seq' label
plt.xticks(num_processes, custom_labels)

# Log scale for y-axis
plt.yscale('log')

# Titles and labels
plt.title('Execution Time vs Number of MPI Processes on 1 Node and 2 Nodes')
plt.xlabel('MPI Process Count')
plt.ylabel('Execution Time (seconds, log scale)')
plt.grid(True, which='both', linestyle='--', alpha=0.6)
plt.legend(loc='upper right')
plt.tight_layout()

plt.savefig("execution_time_vs_processes_1node_vs_2node.png", dpi=300)
plt.show()
