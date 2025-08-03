import matplotlib.pyplot as plt


threads = [2, 4, 8, 16, 32, 64, 96]


execution_time_case_a = [62.5, 33.1, 16.7, 8.5, 5, 2.5, 2]
execution_time_case_b = [58.9, 31.5, 16, 8.2, 5, 2.6, 2]

# Speedup = Time at 1 thread / Time at n threads
speedup_case_a = [61.5 / t for t in execution_time_case_a]
speedup_case_b = [64.2 / t for t in execution_time_case_b]

# Plotting
plt.figure(figsize=(8, 6))
plt.plot(threads, speedup_case_a, 'o-b', label='case a')
plt.plot(threads, speedup_case_b, 's--r', label='case b')
plt.xlabel('Number of Threads (CPUs)')
plt.ylabel('Speedup')
plt.title('Speedup vs Number of Threads (CPUs)')
plt.legend()
plt.grid(True)
plt.xticks(threads)
plt.show()
