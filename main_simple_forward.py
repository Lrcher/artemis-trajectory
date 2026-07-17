# main_simple_forward.py
import numpy as np
import spiceypy as spice
from propagator import ArtemisPropagator
from artemis_phases import get_leo_state
from visualize import plot_trajectory

def apply_burn(state, dv_vector):
    """Add instantaneous ΔV (km/s) to velocity."""
    new_state = state.copy()
    new_state[3:6] += dv_vector
    return new_state

def main():
    # -------- Initialise SPICE & Propagator --------
    prop = ArtemisPropagator('kernels/meta_kernel.txt')

    # -------- Mission Timeline (from Artemis I) --------
    t_tli  = spice.str2et('2022-11-16 06:47:00 TDB')   # TLI
    t_opf  = spice.str2et('2022-11-21 12:44:00 TDB')   # Outbound Powered Flyby
    t_dri  = spice.str2et('2022-11-25 00:00:00 TDB')   # DRO Insertion
    t_drd  = spice.str2et('2022-12-01 00:00:00 TDB')   # DRO Departure
    t_rpf  = spice.str2et('2022-12-05 12:00:00 TDB')   # Return Powered Flyby
    t_end  = spice.str2et('2022-12-11 17:40:00 TDB')   # Splashdown

    # -------- Initial State (LEO) --------
    leo_state = get_leo_state(prop, t_tli, inclination=28.5)

    # -------- Burn Definitions (from Batcha paper, km/s) --------
    # TLI: tangential to LEO velocity, magnitude 2.802 km/s
    v_leo = leo_state[3:6]
    v_dir = v_leo / np.linalg.norm(v_leo)
    dv_tli = 2.802 * v_dir

    # OPF: approximate direction (placeholder)
    dv_opf = np.array([0.0, 0.0, 0.320])

    # DRO Insertion: ~0.15 km/s (retrograde)
    dv_dri = np.array([0.0, -0.150, 0.0])

    # DRO Departure: ~0.15 km/s
    dv_drd = np.array([0.0, 0.150, 0.0])

    # Return Powered Flyby: ~0.2 km/s
    dv_rpf = np.array([0.0, 0.0, -0.200])

    # -------- Propagate phase by phase --------
    traj_segments = []
    times_full = []

    # Post‑TLI state
    state = apply_burn(leo_state, dv_tli)

    # Segment 1: TLI → OPF
    sol1 = prop.propagate(state, (t_tli, t_opf))
    traj_segments.append(sol1.y.T)          # (N,6) positions + velocities
    times_full.extend(sol1.t)
    state = sol1.y[:, -1]                  # final state

    # Apply OPF burn
    state = apply_burn(state, dv_opf)

    # Segment 2: OPF → DRI
    sol2 = prop.propagate(state, (t_opf, t_dri))
    traj_segments.append(sol2.y[:, 1:].T)  # skip first point to avoid duplicate
    times_full.extend(sol2.t[1:])
    state = sol2.y[:, -1]

    # Apply DRI burn
    state = apply_burn(state, dv_dri)

    # Segment 3: DRI → DRD (DRO stay)
    sol3 = prop.propagate(state, (t_dri, t_drd))
    traj_segments.append(sol3.y[:, 1:].T)
    times_full.extend(sol3.t[1:])
    state = sol3.y[:, -1]

    # Apply DRD burn
    state = apply_burn(state, dv_drd)

    # Segment 4: DRD → RPF
    sol4 = prop.propagate(state, (t_drd, t_rpf))
    traj_segments.append(sol4.y[:, 1:].T)
    times_full.extend(sol4.t[1:])
    state = sol4.y[:, -1]

    # Apply RPF burn
    state = apply_burn(state, dv_rpf)

    # Segment 5: RPF → End
    sol5 = prop.propagate(state, (t_rpf, t_end))
    traj_segments.append(sol5.y[:, 1:].T)
    times_full.extend(sol5.t[1:])

    # -------- Stack segments with safety fix --------
    cleaned = []
    for seg in traj_segments:
        if seg.ndim == 1:
            seg = seg.reshape(1, -1)
        if seg.shape[1] != 6:
            seg = seg[:, :6]
        cleaned.append(seg)
    full_traj = np.vstack(cleaned)

    # -------- Plot --------
    plot_trajectory(full_traj, np.array(times_full))

if __name__ == '__main__':
    main()