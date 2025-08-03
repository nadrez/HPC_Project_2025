import numpy as np
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("size", type=int, help="Matrix dimension N (NxN)")
parser.add_argument("fileA", type=str, help="Output file name for Matrix A")
parser.add_argument("fileB", type=str, help="Output file name for Matrix B")
args = parser.parse_args()

# Use double precision floats to match C 'double'
A = np.random.uniform(0.0, 100.0, size=(args.size, args.size)).astype(np.float64)
B = np.random.uniform(0.0, 100.0, size=(args.size, args.size)).astype(np.float64)

np.savetxt(args.fileA, A, delimiter=",", fmt="%.6f")
np.savetxt(args.fileB, B, delimiter=",", fmt="%.6f")
