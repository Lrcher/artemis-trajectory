#propagator
import numpy as np
from scipy.integrate import solve_ivp
from gravity_loader import load_gfc
import spiceypy as spice

class ArtemisPropagator:
    def __init__(self, kernel_path='kernels/meta_kernel.txt',
                 earth_grav_degree=200, moon_grav_degree=100):
        spice.furnsh(kernel_path)
        self.GM = {
            'EARTH': 398600.4418,
            'MOON':  4902.8000,
            'SUN':   132712440041.9394,
            'JUPITER': 126712764.1332,
            'VENUS':   324858.5920,
        }
        self.RE = 6378.1363          # Earth equatorial radius (km)
        self.RM = 1737.4             # Moon equatorial radius (km)
        self.earth_deg = earth_grav_degree
        self.moon_deg = moon_grav_degree

        # Load real Earth gravity model
        self.earth_C, self.earth_S = load_gfc('GGM02C.gfc', earth_grav_degree)

        # Moon coefficients: placeholder, you will load GRGM660PRIM later
        self.moon_C = np.zeros((moon_grav_degree+1, moon_grav_degree+1))
        self.moon_S = np.zeros((moon_grav_degree+1, moon_grav_degree+1))

    def _sph_harm_acc(self, r_bf, C, S, GM, R, lmax):
        """
        Compute acceleration in body-fixed frame using spherical harmonics.
        r_bf: position in body-fixed frame (km)
        C, S: fully normalised coefficients (n x m arrays)
        GM, R: gravitational parameter and reference radius
        lmax: maximum degree
        Returns acceleration vector in km/s^2 (body-fixed)
        """
        x, y, z = r_bf
        r = np.linalg.norm(r_bf)
        if r < 1e-6:
            return np.zeros(3)

        lat = np.arcsin(z / r)
        lon = np.arctan2(y, x)
        sin_phi = z / r
        cos_phi = np.sqrt(x**2 + y**2) / r

        # Precompute (R/r)^n factors
        factor = np.ones(lmax+1)
        for n in range(1, lmax+1):
            factor[n] = factor[n-1] * (R / r)

        # Compute fully normalised associated Legendre functions and derivatives
        # using the standard recursion (Holmes & Featherstone).
        P = np.zeros((lmax+1, lmax+1))
        dP = np.zeros((lmax+1, lmax+1))   # derivative w.r.t. latitude (dP/dφ)

        # Seed values
        P[0,0] = 1.0
        dP[0,0] = 0.0
        if lmax >= 1:
            P[1,0] = np.sqrt(3.0) * sin_phi
            dP[1,0] = np.sqrt(3.0) * cos_phi
            P[1,1] = np.sqrt(3.0) * cos_phi
            dP[1,1] = -np.sqrt(3.0) * sin_phi

        for n in range(2, lmax+1):
            # Sectoral (m=n)
            P[n,n] = np.sqrt((2*n+1)/(2*n)) * cos_phi * P[n-1,n-1]
            dP[n,n] = -n * sin_phi/cos_phi * P[n,n]   # derivative w.r.t. φ
            # Near-poles protection
            if cos_phi == 0:
                dP[n,n] = 0.0
            # Tesseral (m = n-1)
            P[n,n-1] = np.sqrt(2*n+1) * sin_phi * P[n-1,n-1]
            dP[n,n-1] = np.sqrt(2*n+1) * (cos_phi * P[n-1,n-1] + sin_phi * dP[n-1,n-1])
            # Other orders
            for m in range(n-2, -1, -1):
                a = np.sqrt(((2*n+1)*(2*n-1)) / ((n+m)*(n-m)))
                b = np.sqrt(((n-m-1)*(n+m-1)*(2*n+1)) / ((n+m)*(n-m)*(2*n-3)))
                P[n,m] = a * sin_phi * P[n-1,m] - b * P[n-2,m]
                dP[n,m] = a * (cos_phi * P[n-1,m] + sin_phi * dP[n-1,m]) - b * dP[n-2,m]

        # Compute accelerations: radial (r), south (phi), east (lambda)
        a_r = 0.0
        a_phi = 0.0
        a_lambda = 0.0
        for n in range(2, lmax+1):   # start from 2 because n=0,1 are zeroed
            for m in range(0, n+1):
                Cnm = C[n,m]
                Snm = S[n,m]
                cos_m_lambda = np.cos(m * lon)
                sin_m_lambda = np.sin(m * lon)
                term = Cnm * cos_m_lambda + Snm * sin_m_lambda
                term_d = -Cnm * sin_m_lambda + Snm * cos_m_lambda

                a_r -= (n+1) * factor[n] * P[n,m] * term
                a_phi += factor[n] * dP[n,m] * term
                a_lambda += factor[n] * m * P[n,m] * term_d

        # Convert from spherical to Cartesian body-fixed
        # radial direction: (x/r, y/r, z/r)
        # south direction: derivative w.r.t. latitude: (-sin_phi*cos_lon, -sin_phi*sin_lon, cos_phi)
        # east direction: (-sin_lon, cos_lon, 0)
        a_spherical = np.array([a_r, a_phi, a_lambda]) * (GM / (r**2))

        # Unit vectors
        e_r = np.array([x/r, y/r, z/r])
        e_phi_south = np.array([-sin_phi*np.cos(lon), -sin_phi*np.sin(lon), cos_phi])
        e_lambda = np.array([-np.sin(lon), np.cos(lon), 0.0])

        a_bf = a_spherical[0] * e_r + a_spherical[1] * e_phi_south + a_spherical[2] * e_lambda
        return a_bf

    def earth_harmonics_acc(self, r_j2000, t):
        rot = spice.pxform('J2000', 'ITRF93', t)
        r_bf = rot @ r_j2000
        a_bf = self._sph_harm_acc(r_bf, self.earth_C, self.earth_S,
                                  self.GM['EARTH'], self.RE, self.earth_deg)
        a_j2000 = rot.T @ a_bf
        return a_j2000

    def third_body_acceleration(self, t, r_sc):
        a_total = np.zeros(3)
        bodies = ['MOON', 'SUN']
        for body in bodies:
            r_body, _ = spice.spkpos(body, t, 'J2000', 'NONE', 'EARTH')
            d = r_body - r_sc
            d_norm = np.linalg.norm(d)
            r_body_norm = np.linalg.norm(r_body)
            a_total += self.GM[body] * (d / d_norm**3 - r_body / r_body_norm**3)
        return a_total

    def acceleration(self, t, state):
        r = state[0:3]
        v = state[3:6]
        a_earth = self.earth_harmonics_acc(r, t)
        a_third = self.third_body_acceleration(t, r)
        a_total = a_earth + a_third
        return np.concatenate([v, a_total])

    def propagate(self, state0, t_span, t_eval=None):
        sol = solve_ivp(
            self.acceleration, t_span, state0,
            method='DOP853', rtol=1e-12, atol=1e-12,
            t_eval=t_eval
        )
        return sol