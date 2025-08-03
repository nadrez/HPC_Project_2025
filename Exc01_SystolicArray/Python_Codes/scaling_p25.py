import matplotlib.pyplot as plt

# Matrix sizes (x-axis)
matrix_sizes = [500, 1000, 2000]

# Execution time data for 1 node
exec_1node = {
    25:  [0.02, 0.27, 1.76],
}

# Execution time data for 2 nodes
exec_2node = {
    25:  [0.06, 0.19, 1.35],
}

# Plot setup
plt.figure(figsize=(10, 6))

# Plot for 1 node
for proc_count, times in exec_1node.items():
    plt.plot(matrix_sizes, times, marker='o', label=f'1 Node - {proc_count} Procs')

# Plot for 2 nodes
for proc_count, times in exec_2node.items():
    plt.plot(matrix_sizes, times, marker='s', linestyle='--', label=f'2 Nodes - {proc_count} Procs')

# Axis, labels, legend
plt.yscale('log')
plt.xlabel("Matrix Size (N x N)")
plt.ylabel("Execution Time (seconds)")
plt.title("Execution Time vs Matrix Size for 25 processes")
plt.xticks(matrix_sizes, [f"{n}x{n}" for n in matrix_sizes])
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig("scaling_p25.png", dpi=300)
plt.show()
