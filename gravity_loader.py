#gravity_loader
import numpy as np

def load_gfc(filename, lmax):
    C = np.zeros((lmax+1, lmax+1))
    S = np.zeros((lmax+1, lmax+1))
    with open(filename) as f:
        for line in f:
            if line.startswith('end_of_head'):
                break
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            n = int(parts[1])
            m = int(parts[2])
            if n <= lmax and m <= n:
                C[n,m] = float(parts[3])
                S[n,m] = float(parts[4]) if len(parts) > 4 else 0.0
    return C, S