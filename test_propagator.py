#test_propagator
from propagator import ArtemisPropagator
import numpy as np

prop = ArtemisPropagator('kernels/meta_kernel.txt')
Re = 6378.1363
alt = 185.0
r0 = np.array([Re+alt, 0.0, 0.0])
v0 = np.array([0.0, np.sqrt(prop.GM['EARTH']/(Re+alt)), 0.0])
state0 = np.concatenate([r0, v0])
t_span = (0, 5400)   # ~ one orbit

sol = prop.propagate(state0, t_span)
print("Propagation successful, final position:", sol.y[0:3, -1])