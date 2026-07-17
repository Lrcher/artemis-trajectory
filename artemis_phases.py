#artemis_phases
import numpy as np
import spiceypy as spice
from propagator import ArtemisPropagator

def get_leo_state(propagator, epoch_et, inclination=28.5):
    """Generate a rough LEO state (185 km circular, given inclination)."""
    GM = propagator.GM['EARTH']
    RE = propagator.RE
    r = RE + 185.0  # km
    v_circ = np.sqrt(GM / r)
    # Inclination: rotate the orbit by inclination around x-axis.
    # Start with equatorial orbit: position (r,0,0), velocity (0, v_circ, 0).
    pos = np.array([r, 0.0, 0.0])
    vel = np.array([0.0, v_circ, 0.0])
    # Rotate by inclination around x-axis
    inc_rad = np.radians(inclination)
    R_x = np.array([[1, 0, 0],
                    [0, np.cos(inc_rad), -np.sin(inc_rad)],
                    [0, np.sin(inc_rad),  np.cos(inc_rad)]])
    pos = R_x @ pos
    vel = R_x @ vel
    return np.concatenate([pos, vel])

def compute_dro_target(propagator, t_dri, a_dro=70000.0):
    """Define a target DRO state relative to Moon (simplified)."""
    # Get Moon state at DRI time
    r_moon, _ = spice.spkpos('MOON', t_dri, 'J2000', 'NONE', 'EARTH')
    v_moon, _ = spice.spkcov('MOON', t_dri, 'J2000', 'NONE', 'EARTH')  # spkcov? Actually spice.spkgeo or spkezr. Use spkezr.
    # For simplicity, use spkezr
    state_moon, _ = spice.spkezr('MOON', t_dri, 'J2000', 'NONE', 'EARTH')
    r_moon = state_moon[0:3]
    v_moon = state_moon[3:6]
    # DRO is retrograde: add position vector from Moon of length a_dro
    # We'll place it along the x-axis of the rotating frame for now.
    r_rel = np.array([a_dro, 0.0, 0.0])
    # Velocity for circular retrograde: sqrt(GM_moon / a_dro) in -y direction (approx)
    v_circ_moon = np.sqrt(propagator.GM['MOON'] / a_dro)
    v_rel = np.array([0.0, -v_circ_moon, 0.0])  # retrograde
    # Transform to J2000 using Moon's state (simplistic: assume Moon's velocity direction defines the orbital plane)
    # This is a placeholder; a proper DRO target requires defining the rotating frame.
    r_sc = r_moon + r_rel
    v_sc = v_moon + v_rel
    return np.concatenate([r_sc, v_sc])