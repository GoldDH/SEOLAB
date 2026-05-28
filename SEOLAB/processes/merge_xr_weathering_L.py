import numpy as np
from ..functions.fn_intidal_erosion import fn_intidal_erosion

# def weathering_model_lognormal(dt, x, R_weathering, supra_elev, elevation, sea_level, dx, delta_elevation):
#     """
#     This model simulates the most simple case of weathering processes at the coast.
#     We believe that the weathering at the coast is caused mainly by the repeated wetting and drying of the rock and aided by the salt precipitation and possibly bio-processes.
#     Note that the erosion rate will not be proportional to the wave energy.

#     - Parameters
#     R_weathering : Retreat rate by weathering, m/yr
#     supra_elev : in vertically, the elevation of erosion occurring by weathering. This should be larger than 0.5.
#     elevation : elevation of topography, in profile
#     """
    
#     # Initialization    
#     delta_elevation = np.zeros_like(elevation)
#     delta_E_cum = np.zeros_like(elevation)

#     thres_low = supra_elev

#     i_lower = np.argmax(elevation > sea_level - thres_low)

#     # To prevent model stop working in case of having landward slope
#     above_supra = elevation > sea_level + supra_elev
#     transitions = np.diff(above_supra.astype(int))
#     section_starts = np.where(transitions == 1)[0] + 1

#     if len(section_starts) == 0:
#         # No section found
#         i_supra = np.argmax(above_supra)
#     else:
#         i_supra = section_starts[-1]
    
#     if i_supra <0:
#         print('WARNING: Invalid shoreline index, skipping erosion step.')
#         return delta_E_cum, delta_elevation # Do not modify if indices are invalid
           
#     # vertical erosion rate is based on L. Malatesta, 2026. Note that the elevation is relative elevation to the sea level
#     if i_lower == i_supra:
#         delta_elevation[i_supra] = - fn_intidal_erosion(supra_elev, R_weathering, z= elevation[i_supra] - sea_level) * dt
#         value = - delta_elevation[i_supra]
#         delta_E_cum[i_supra] += value
#     else:
#         delta_elevation[i_lower:i_supra] = - fn_intidal_erosion(supra_elev, R_weathering, z= elevation[i_lower:i_supra] - sea_level) * dt
#         segment = - delta_elevation[i_lower:i_supra]
#         idx = np.argmax(segment)
#         value = segment[idx]
#         delta_E_cum[i_lower + idx] += value

#     # water depth will not be deeper than (thres_low) m in the platform by weathering
#     for i in np.arange(i_lower,i_supra):
#         if elevation[i] < sea_level - thres_low :
#             delta_elevation[i] = 0
#         elif elevation[i] + delta_elevation[i] < sea_level - thres_low:
#             delta_elevation[i] = sea_level - thres_low - elevation[i]

#     return delta_E_cum, delta_elevation, i_supra


def weathering_model_lognormal(dt, x, R_weathering, supra_elev, elevation, sea_level, dx, delta_elevation):

    # Initialization    
    delta_elevation = np.zeros_like(elevation)
    delta_E_cum     = np.zeros_like(elevation)
    thres_low       = supra_elev

    # ── intertidal mask ───────────────────────────────────────────────────────
    intertidal = (elevation > sea_level - thres_low) & \
                 (elevation <= sea_level + supra_elev)

    if not np.any(intertidal):
        print('WARNING: No intertidal zone found, skipping erosion step.')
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