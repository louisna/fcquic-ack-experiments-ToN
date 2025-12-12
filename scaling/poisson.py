#!/usr/bin/env python3
import random
import sys

N = 1000
LAMBDA = float(sys.argv[1])

times = []
t = 0.0

for _ in range(N):
    t += random.expovariate(LAMBDA)
    times.append(t)

with open("poisson-time.txt", "w+") as fd:
    for t in times:
        fd.write(f"{t}\n")
