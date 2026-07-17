# 🚀 Artemis I – High‑Fidelity Trajectory Propagator

A Python toolkit for high‑precision numerical integration of Earth‑Moon trajectories, built around the Artemis I mission profile.  
The propagator uses a **200‑degree spherical harmonic gravity model** (GGM02C), **third‑body perturbations** from the Moon and Sun, and **SPICE ephemerides** for accurate planetary positions and coordinate frame rotations.

## ✨ Features

- **Full Earth gravity model** – degree 200 GGM02C (GRACE) via recursive Legendre algorithms
- **Third‑body perturbations** – Moon and Sun with indirect term correction
- **SPICE‑based ephemeris** – JPL DE421 (or DE440) kernels for frames, orientations, and planetary positions
- **Variable‑step integrator** – explicit Runge‑Kutta 8(5,3) (`DOP853`) with tight tolerances (rtol=1e-12)
- **Impulsive manoeuvre model** – instantaneous ΔV applied at mission event times
- **Multiple‑shooting framework** – ready for trajectory optimisation
- **3D interactive visualisation** – Plotly plots of the spacecraft path, Earth, and Moon orbit
- **Modular design** – easily swap gravity models or add new perturbations

## 🧭 Mission Phases Modelled (Artemis I)

| Phase | Event | Approx. ΔV (km/s) |
|-------|-------|-------------------|
| 1 | Trans‑Lunar Injection (TLI) | 2.802 |
| 2 | Outbound Powered Flyby (OPF) | 0.320 |
| 3 | Distant Retrograde Orbit Insertion (DRI) | 0.150 |
| 4 | DRO Departure (DRD) | 0.150 |
| 5 | Return Powered Flyby (RPF) | 0.200 |
| 6 | Splashdown | – |

The forward simulation (`main_simple_forward.py`) stitches these events together using placeholder burn directions – a Lambert‑targeted version is under development.

## 📁 Repository Structure

```
artemis-recreation/
├── propagator.py          # Core integrator with Earth harmonics & third bodies
├── gravity_loader.py      # Parser for .gfc gravity coefficient files
├── artemis_phases.py      # Mission‑specific helpers (LEO state, burn computation)
├── shooting.py            # Multiple‑shooting constraint setup
├── visualize.py           # 3D Plotly trajectory plot
├── main_simple_forward.py # Forward simulation of the full Artemis I timeline
├── test_propagator.py     # Unit test: propagate a LEO orbit for validation
├── kernels/               # SPICE kernels (not included – see setup)
├── requirements.txt       # Python dependencies
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/artemis-recreation.git
cd artemis-recreation
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Download the SPICE kernels
The kernels are **not included** due to size and licensing. Place them inside the `kernels/` folder.

**Required files:**
- `de421.bsp` (planetary ephemeris, ~17 MB) – if unavailable, use `de440.bsp`
- `moon_pa_de421_1900-2050.bpc` (lunar orientation)
- `moon_080317.tf` (lunar frame definition)
- `earth_latest_high_prec.bpc` (Earth orientation)
- `naif0012.tls` (leap seconds)
- `pck00010.tpc` (generic PCK)

Download them from the [NAIF server](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/).  
Alternatively, use the provided script (coming soon) or follow the instructions in `kernels/README.md`.

### 5. Obtain the Earth gravity model
The file `GGM02C.gfc` is also required (degree 200). Download it from [ICGEM](http://icgem.gfz-potsdam.de/getmodel/gfc/ggm02c/200/GGM02C.gfc) and place it in the project root.  
A fallback script that extracts coefficients from `pyshtools` is available if the direct download fails – see the paper or the GitHub wiki.

## 🚀 Running the Forward Simulation

Once the kernels and gravity file are in place:

```bash
python main_simple_forward.py
```

This will:
- Propagate the spacecraft from TLI to splashdown
- Apply the impulsive burns at the prescribed epochs
- Open an interactive 3D plot in your browser (Plotly)

To validate the propagator alone:
```bash
python test_propagator.py
```

## 📊 Visualisation

The plot shows:
- **Blue line** – Orion spacecraft trajectory
- **Green semi‑transparent sphere** – Earth
- **Grey line** – Moon’s orbit (sampled during the mission)
- **White dot** – Moon’s final position

You can rotate, zoom, and pan interactively.

## 🧪 Theoretical Background

The equations of motion are integrated in the Earth‑centred inertial frame J2000. The acceleration is computed as:

\[
\mathbf{a} = \mathbf{a}_{\text{Earth harmonics}} + \mathbf{a}_{\text{third bodies}}
\]

- **Earth gravity**: spherical harmonic expansion up to degree 200, using fully normalised coefficients (Cnm, Snm) and the recursive Holmes‑Featherstone algorithm.
- **Third‑body**: direct and indirect terms for Moon and Sun, with positions from SPICE.
- **Coordinate frames**: Earth‑fixed accelerations (ITRF93) are rotated to J2000 using the SPICE `pxform` matrix.

A multiple‑shooting scheme (`shooting.py`) is provided to set up trajectory optimisation, where the variables are the intermediate states and ΔV vectors; continuity constraints form a root‑finding problem ready for SLSQP or other solvers.

## 📈 Current Status & Roadmap

- ✅ High‑fidelity Earth‑only propagation with J2 and full harmonics
- ✅ Third‑body perturbations (Moon & Sun)
- ✅ Forward simulation of all Artemis I phases
- ✅ 3D visualisation
- ✅ Multiple‑shooting framework (verified with true‑solution zero residual)
- ⏳ Lambert targeting for burn directions
- ⏳ Full optimisation of the ΔV sequence
- ⏳ Lunar gravity model (GRGM660PRIM)
- ⏳ Solar radiation pressure
- ⏳ Comparison with actual Orion SPK data

## 📚 References

- Holmes & Featherstone (2002) – Legendre recursion
- Tapley et al. (2005) – GGM02C model
- Batcha et al. (2020) – Artemis I trajectory design
- SPICE Toolkit – NASA NAIF

## 🤝 Contributing

This project was developed as an internship assignment. Pull requests and suggestions are welcome!

## 📄 License

MIT License – see `LICENSE` file for details.
```

Make sure to replace `yourusername` with your actual GitHub username. You can also add a `requirements.txt` file listing `numpy`, `scipy`, `matplotlib`, `spiceypy`, `plotly`, and `pyshtools` if needed. Let me know if you want the content for `requirements.txt` as well.
