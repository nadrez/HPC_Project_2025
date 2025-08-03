import matplotlib.pyplot as plt

threads = [2, 4, 8, 16, 32, 64, 96, 200] 
times1 = [31, 33.1, 33.6, 33.8, 34.3, 35.3, 36.3, 39.6]   # case b


plt.figure(figsize=(8, 6))
plt.plot(threads, times1, marker='o', linestyle='-', color='b', label='case a')

plt.title('Execution Time with 4 CPU cores - Case a')
plt.xlabel('Number of Threads')
plt.ylabel('Execution Time (seconds)')
plt.grid(True)
plt.xticks(threads)  
plt.legend()
plt.tight_layout()

plt.savefig("execution_time_a_C04_vs_threads_comparison.png")
plt.show()
