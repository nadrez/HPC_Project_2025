import matplotlib.pyplot as plt

threads = [4, 8, 16, 32, 64, 96, 128, 150, 200, 256] 
times1 = [15.6, 8, 4.5, 2.9, 2.8, 2, 4.2, 4.3, 4.8, 5.7]   # case b


plt.figure(figsize=(8, 6))
plt.plot(threads, times1, marker='o', linestyle='-', color='b', label='case b')

plt.title('Execution Time with 96 CPU cores - Case b')
plt.xlabel('Number of Threads')
plt.ylabel('Execution Time (seconds)')
plt.grid(True)
plt.xticks(threads)  
plt.legend()
plt.tight_layout()

plt.savefig("execution_time_a_C96_vs_threads_comparison.png")
plt.show()
