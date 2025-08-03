import matplotlib.pyplot as plt

# Choose matrix size to display, e.g. 1000 x 1000
matrix_size_label = "1000 x 1000"

# MPI process counts (columns)
num_processes = ['sequential', '4', '16', '25', '64']

# Execution times for 1 node and 2 nodes for chosen matrix size
exec_time_1node = [3.3, 1.17, 0.25, 0.27, 0.08]
exec_time_2node = [3.3, 1.21, 0.25, 0.19, 0.09]

# Row labels (nodes)
row_labels = ['1 Node', '2 Nodes']

# Prepare display data with 2 decimals
data = [
    [f"{t:.2f}" for t in exec_time_1node],
    [f"{t:.2f}" for t in exec_time_2node]
]

fig, ax = plt.subplots(figsize=(10, 2))
ax.axis('off')  # Hide axes

# Create the table
table = ax.table(
    cellText=data,
    rowLabels=row_labels,
    colLabels=num_processes,
    cellLoc='center',
    rowLoc='center',
    loc='center'
)

# Style
table.auto_set_font_size(False)
table.set_fontsize(12)
table.scale(1.2, 1.5)

# Bold headers and row labels, add light background
for key, cell in table.get_celld().items():
    if key[0] == 0 or key[1] == -1:
        cell.set_text_props(weight='bold', fontsize=13)
        cell.set_facecolor('#f0f0f0')

plt.title(f"Execution Times (seconds) for Matrix Size {matrix_size_label}", fontsize=14, pad=20)
plt.tight_layout()
plt.savefig("execution_time_single_matrix_size_comparison.png", dpi=300)
plt.show()
