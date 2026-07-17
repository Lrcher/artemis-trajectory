# SPICE Kernels for Artemis I Trajectory Propagator

This project relies on NASA's **SPICE** system for planetary ephemerides, body orientations, and time conversions. Because the kernel files are large and some have specific redistribution terms, they are **not included** in this repository.  
Follow the instructions below to download the required kernels into this folder.

## Required Kernels

| File | Purpose | Size |
|------|---------|------|
| `de421.bsp` (or `de440.bsp`) | Planetary and lunar ephemeris (Earth, Moon, Sun, planets) | ~17 MB |
| `moon_pa_de421_1900-2050.bpc` | Lunar orientation (physical librations) for DE421 | ~1.1 MB |
| `moon_080317.tf` | Lunar frame definition (Moon body‑fixed frame) | ~2 KB |
| `earth_latest_high_prec.bpc` | Earth orientation (ITRF93 ↔ J2000) | ~3.5 MB |
| `naif0012.tls` | Leap seconds kernel | ~5 KB |
| `pck00010.tpc` | Generic PCK constants (radii, rotation parameters) | ~120 KB |

> **Note:** If `de421.bsp` is unavailable, you can use `de440.bsp` – it is equally accurate for this project. You must then also use `moon_pa_de440_200625.bpc`.

## Download Instructions

All kernels are freely available from the [NAIF server](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/).  
Run the following commands inside this `kernels/` folder:

```bash
# Generic SPK (ephemeris) – choose one:
curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de421.bsp
# OR if the above fails:
# curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440.bsp

# Lunar PCK (orientation) – use the matching version:
curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/moon_pa_de421_1900-2050.bpc
# OR for DE440:
# curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/moon_pa_de440_200625.bpc

# Lunar frame definition:
curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/fk/satellites/moon_080317.tf

# Earth high‑precision PCK:
curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/earth_latest_high_prec.bpc

# Leap seconds:
curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls

# Generic PCK constants:
curl -L -O https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/pck00010.tpc
```

**Alternative:** You can download the files using your browser by navigating to the links and saving them in this folder.

## Verifying the Download

After downloading, check the file sizes:

```bash
ls -lh de421.bsp moon_pa_de421_1900-2050.bpc earth_latest_high_prec.bpc pck00010.tpc naif0012.tls moon_080317.tf
```

A healthy `de421.bsp` should be around **16–17 MB** (not a few hundred bytes). If it is tiny, the download failed – try again or use `wget`.

## The Meta‑Kernel

The project uses a meta‑kernel file (`kernels/meta_kernel.txt`) that lists all the kernels to load. An example is provided in the project root. Copy it into this folder and adjust the kernel names if you used `de440.bsp` instead of `de421.bsp`.  
The meta‑kernel should contain:

```
KPL/MK

\begindata

PATH_VALUES     = ( 'kernels' )
PATH_SYMBOLS    = ( 'KERNELS' )

KERNELS_TO_LOAD = (
   '$KERNELS/de421.bsp'
   '$KERNELS/moon_pa_de421_1900-2050.bpc'
   '$KERNELS/moon_080317.tf'
   '$KERNELS/naif0012.tls'
   '$KERNELS/earth_latest_high_prec.bpc'
   '$KERNELS/pck00010.tpc'
)

\begintext

Meta‑kernel for Artemis I recreation.
```

If you use `de440.bsp`, replace the first kernel name and the lunar PCK accordingly.

## Testing SPICE

After everything is in place, run this Python snippet from the project’s root directory:

```python
import spiceypy as spice
spice.furnsh('kernels/meta_kernel.txt')
pos, _ = spice.spkpos('MOON', 0, 'J2000', 'NONE', 'EARTH')
print('Moon position at J2000:', pos)
```

You should see a vector of three numbers. If you get a `SpiceNOLOADEDFILES` error, double‑check that the meta‑kernel file is present and that all kernel files are valid.
