from thelib.hasher import *
from time import perf_counter
from random import randbytes
from hashlib import sha256
iteration = 1_000_000

print("Generating random data...")
data = [randbytes(32) for _ in range(iteration)]

print("Start!")

t = perf_counter()

for d in data:
    Hashs.b256(d)

tt = perf_counter() - t

print(f"Iterations:  {iteration:,}")
print(f"Total time:  {tt:.6f}s")
print(f"Average:     {tt / iteration * 1e6:.3f} µs")
print(f"Hashes/s:    {iteration / tt:,.2f}")
print(f"Throughput:  {iteration * 32 / tt / 1e6:.3f} MB/s")
print("Start!")

t = perf_counter()

for d in data:
    sha256(d).digest()

tt = perf_counter() - t

print(f"Iterations:  {iteration:,}")
print(f"Total time:  {tt:.6f}s")
print(f"Average:     {tt / iteration * 1e6:.3f} µs")
print(f"Hashes/s:    {iteration / tt:,.2f}")
print(f"Throughput:  {iteration * 32 / tt / 1e6:.3f} MB/s")
