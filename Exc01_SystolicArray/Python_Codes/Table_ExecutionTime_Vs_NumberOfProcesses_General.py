import matplotlib.pyplot as plt
import numpy as np

# Data setup
num_processes = ['seq', '4', '16', '25', '64']

# Combine labels and data for both nodes and matrix sizes
row_labels = [
    '1 Node - 500 x 500',
    '1 Node - 1000 x 1000',
    '1 Node - 2000 x 2000',
    '2 Nodes - 500 x 500',
    '2 Nodes - 1000 x 1000',
    '2 Nodes - 2000 x 2000',
]

data = [
    [0.3, 0.1, 0.03, 0.02, None],
    [3.3, 1.17, 0.25, 0.27, 0.08],
    [31.2, 7.74, 2.51, 1.76, 1.0],
    [0.3, 0.12, 0.06, 0.02, None],
    [3.3, 1.21, 0.25, 0.19, 0.09],
    [31.2, 9.2, 2.41, 1.35, 0.71],
]

# Replace None with empty strings for display
display_data = []
for row in data:
    display_data.append([f"{x:.2f}" if x is not None else "" for x in row])

# Create figure and axis for table
fig, ax = plt.subplots(figsize=(12, 4))
ax.axis('off')  # hide axes

# Create the table
table = ax.table(
    cellText=display_data,
    rowLabels=row_labels,
    colLabels=num_processes,
    cellLoc='center',
    rowLoc='center',
    loc='center'
)

# Style the table: font size, scaling, etc.
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1.2, 1.5)

# Bold headers and row labels
for key, cell in table.get_celld().items():
    if key[0] == 0 or key[1] == -1:
        cell.set_text_props(weight='bold', fontsize=11)
        cell.set_facecolor('#f0f0f0')

plt.title("Execution Times (seconds) for MPI Processes and Matrix Sizes", fontsize=14, pad=20)

plt.tight_layout()
plt.savefig("execution_time_table.png", dpi=300)
plt.show()
