import numpy as np

def weathering_model(dt, x, R_weathering, supra_elev, elevation, sea_level, dx, delta_elevation):
    """
    This model simulates the most simple case of weathering processes at the coast.
    We believe that the weathering at the coast is caused mainly by the repeated wetting and drying of the rock and aided by the salt precipitation and possibly bio-processes.
    Note that the erosion rate will not be proportional to the wave energy.

    - Parameters
    R_weathering : Retreat rate by weathering, m/yr
    supra_elev : in vertically, the elevation of erosion occurring by weathering. This should be larger than 0.5.
    elevation : elevation of topography, in profile
    """
    
    # Initialization    
    delta_elevation = np.zeros_like(elevation)
    delta_E_cum = np.zeros_like(elevation)
    thres_low = 0

    intertidal = (elevation > sea_level - thres_low) & \
                 (elevation <= sea_level + supra_elev)
                 
    if not np.any(intertidal):
        print('WARNING: No intertidal zone found, skipping erosion step.')
        return delta_E_cum, delta_elevation, 0

    # ── apply erosion everywhere in intertidal mask ───────────────────────────
    delta_elevation[intertidal] = -R_weathering * dt
    
    # water depth will not be deeper than (thres_low) m in the platform by weathering
    for i in np.where(intertidal)[0]:
        if elevation[i] < sea_level - thres_low :
            delta_elevation[i] = 0
        elif elevation[i] + delta_elevation[i] < sea_level - thres_low:
            delta_elevation[i] = sea_level - thres_low - elevation[i]


    # supra edge for damage tracking
    supra_edge   = np.diff(intertidal.astype(int)) == -1
    supra_idx    = np.where(supra_edge)[0]
    delta_E_cum[supra_idx] += R_weathering * dt
    i_supra = supra_idx[-1] if len(supra_idx) > 0 else 0

    return delta_E_cum, delta_elevation, i_supra