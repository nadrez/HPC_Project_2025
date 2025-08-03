import matplotlib.pyplot as plt

num_processes = ['seq', '4', '16', '25', '64']
exec_time_500 = [0.3, 0.1, 0.03, 0.02, None]
exec_time_1000 = [3.3, 1.17, 0.25, 0.27, 0.08]
exec_time_2000 = [31.2, 7.74, 2.51, 1.76, 1.0]

def fmt(val):
    return f"{val:.2f}" if val is not None else "N/A"

# Prepare data for the table
table_data = []
for i in range(len(num_processes)):
    row = [
        num_processes[i],
        fmt(exec_time_500[i]),
        fmt(exec_time_1000[i]),
        fmt(exec_time_2000[i])
    ]
    table_data.append(row)

# Create figure and axis without plot
fig, ax = plt.subplots(figsize=(8, 3))  # Adjust size as needed
ax.axis('tight')
ax.axis('off')

# Create the table
col_labels = ['Processes', '500 x 500', '1000 x 1000', '2000 x 2000']
table = ax.table(cellText=table_data,
                 colLabels=col_labels,
                 cellLoc='center',
                 loc='center')

table.auto_set_font_size(False)
table.set_fontsize(12)
table.scale(1, 2)  # scale width and height of cells

# Add a label "Matrix Size" spanning the three matrix columns
# Coordinates are relative to the figure (0 = left/bottom, 1 = right/top)
# Adjust the x position and y position accordingly
plt.text(0.55, 0.9, "Matrix Size", fontsize=14, fontweight='bold', ha='center', va='center', transform=fig.transFigure)

# Save the table as image
plt.savefig("execution_time_table_with_label.png", bbox_inches='tight', dpi=300)
plt.show()
