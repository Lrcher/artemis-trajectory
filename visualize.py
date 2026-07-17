#visualize
import numpy as np
import plotly.graph_objects as go
import spiceypy as spice

def plot_trajectory(full_traj, times):
    """
    full_traj: Nx3 or Nx6 array of positions (km)
    times: array of ephemeris times (seconds past J2000)
    """
    # Use only positions
    if full_traj.shape[1] >= 6:
        pos = full_traj[:, :3]
    else:
        pos = full_traj

    fig = go.Figure()

    # Spacecraft trajectory
    fig.add_trace(go.Scatter3d(
        x=pos[:,0], y=pos[:,1], z=pos[:,2],
        mode='lines',
        line=dict(color='dodgerblue', width=2),
        name='Orion'
    ))

    # Earth (sphere of radius ~RE)
    RE = 6378.1363
    u = np.linspace(0, 2*np.pi, 100)
    v = np.linspace(0, np.pi, 100)
    x = RE * np.outer(np.cos(u), np.sin(v))
    y = RE * np.outer(np.sin(u), np.sin(v))
    z = RE * np.outer(np.ones(np.size(u)), np.cos(v))
    fig.add_trace(go.Surface(
        x=x, y=y, z=z,
        colorscale=[[0, 'green'], [1, 'green']],
        showscale=False,
        opacity=0.5,
        name='Earth'
    ))

    # Moon trajectory (sampled over the mission)
    # Sample every 100th point to keep speed reasonable
    moon_traj = []
    sample_times = times[::max(1, len(times)//100)]
    for t in sample_times:
        r_moon, _ = spice.spkpos('MOON', t, 'J2000', 'NONE', 'EARTH')
        moon_traj.append(r_moon)
    moon_traj = np.array(moon_traj)

    fig.add_trace(go.Scatter3d(
        x=moon_traj[:,0], y=moon_traj[:,1], z=moon_traj[:,2],
        mode='lines',
        line=dict(color='gray', width=1),
        name='Moon orbit'
    ))

    # Moon sphere at a reference position (optional)
    # For simplicity, just mark the last Moon position with a point
    fig.add_trace(go.Scatter3d(
        x=[moon_traj[-1,0]], y=[moon_traj[-1,1]], z=[moon_traj[-1,2]],
        mode='markers',
        marker=dict(size=5, color='white'),
        name='Moon'
    ))

    fig.update_layout(
        scene=dict(
            xaxis_title='X (km)',
            yaxis_title='Y (km)',
            zaxis_title='Z (km)',
            aspectmode='data'
        ),
        title='Artemis I Trajectory (Simplified Forward Simulation)'
    )
    fig.show()