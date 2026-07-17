#shooting
import numpy as np
from propagator import ArtemisPropagator

class MultipleShooting:
    def __init__(self, propagator, node_times, fixed_initial_state):
        self.prop = propagator
        self.times = np.asarray(node_times)  # N+1 nodes
        self.state0 = np.asarray(fixed_initial_state)
        self.n_nodes = len(self.times)
        self.n_segments = self.n_nodes - 1
        # Assume burns at start of each segment (first segment includes TLI)
        self.n_burns = self.n_segments
        # Variables: (n_nodes-1)*6 states + n_burns*3 ΔVs
        self.n_vars = (self.n_nodes - 1)*6 + self.n_burns*3

    def unpack(self, x):
        idx = 0
        states = [self.state0]
        for i in range(1, self.n_nodes):
            s = x[idx:idx+6]
            states.append(s)
            idx += 6
        dvs = []
        for i in range(self.n_burns):
            dv = x[idx:idx+3]
            dvs.append(dv)
            idx += 3
        return states, dvs

    def residuals(self, x):
        states, dvs = self.unpack(x)
        res = []
        for i in range(self.n_segments):
            t0 = self.times[i]
            tf = self.times[i+1]
            # Apply burn
            s_start = states[i].copy()
            s_start[3:6] += dvs[i]
            # Propagate
            sol = self.prop.propagate(s_start, (t0, tf))
            s_end = sol.y[:, -1]
            res.extend(s_end - states[i+1])
        return np.array(res)