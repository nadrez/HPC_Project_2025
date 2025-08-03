import numpy as np
import matplotlib.pyplot as plt

# Load the snapshot file
grid = np.loadtxt("snapshot_10000.txt")

# Plot the heatmap
plt.imshow(grid, cmap='hot', interpolation='nearest')
plt.gca().invert_yaxis()
plt.colorbar(label='Temperature (°C)')
plt.title("Heat Diffusion Snapshot (final)")
plt.show()
