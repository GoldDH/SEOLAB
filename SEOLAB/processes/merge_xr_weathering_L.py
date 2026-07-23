import numpy as np
from ..functions.fn_intidal_erosion import fn_intidal_erosion

def weathering_model_lognormal(dt, x, R_weathering, supra_elev, elevation, sea_level, dx, delta_elevation):

    # Initialization    
    delta_elevation = np.zeros_like(elevation)
    delta_E_cum     = np.zeros_like(elevation)
    thres_low       = supra_elev

    # ── intertidal mask ───────────────────────────────────────────────────────
    intertidal = (elevation > sea_level - thres_low) & \
                 (elevation <= sea_level + supra_elev)

    if not np.any(intertidal):
        return delta_E_cum, delta_elevation, 0

    # ── apply lognormal erosion across all intertidal points ─────────────────
    z_intertidal = elevation[intertidal] - sea_level   # relative elevation
    erosion_rate = fn_intidal_erosion(supra_elev, R_weathering, z=z_intertidal)
    delta_elevation[intertidal] = -erosion_rate * dt

    # ── track damage at point of maximum erosion per section ─────────────────
    # find each intertidal section separately
    intertidal_int   = intertidal.astype(int)
    section_starts   = np.where(np.diff(intertidal_int) == 1)[0] + 1
    section_ends     = np.where(np.diff(intertidal_int) == -1)[0] + 1

    # handle edge cases where section starts/ends at boundary
    if intertidal[0]:
        section_starts = np.concatenate([[0], section_starts])
    if intertidal[-1]:
        section_ends = np.concatenate([section_ends, [len(intertidal)]])

    for i_start, i_end in zip(section_starts, section_ends):
        segment = -delta_elevation[i_start:i_end]
        if len(segment) > 0:
            idx   = np.argmax(segment)
            value = segment[idx]
            delta_E_cum[i_start + idx] += value

    # ── threshold correction ──────────────────────────────────────────────────
    too_deep = intertidal & (elevation < sea_level - thres_low)
    delta_elevation[too_deep] = 0

    would_be_too_deep = intertidal & \
                        (elevation + delta_elevation < sea_level - thres_low)
    delta_elevation[would_be_too_deep] = \
        sea_level - thres_low - elevation[would_be_too_deep]

    # return last supra index for compatibility
    i_supra = section_ends[-1] if len(section_ends) > 0 else 0

    return delta_E_cum, delta_elevation, i_supra