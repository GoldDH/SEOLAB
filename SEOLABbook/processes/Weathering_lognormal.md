# Weathering_lognormal

## Overview

Weathering model using a lognormal erosion rate profile across the intertidal zone, based on Malatesta (2026). Unlike {doc}`Weathering <processes/Weathering>`, which applies a uniform rate, this model assigns higher erosion rates to the upper intertidal zone where wetting-drying frequency peaks. The erosion rate profile follows a lognormal distribution relative to mean sea level.

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `R_weathering` | `xs.variable` | `in` | Maximum weathering rate (m/yr), default `5e-3` |

*(All inherited variables from {doc}`ErosionModel <processes/marine>` are also available.)*


## Full code

```python
@xs.process
class Weathering_lognormal(ErosionModel):
    """
    This is erosion model which makes only vertical erosion
    The erosion rate is based on (L. Malatesta, 2026)
    """

    R_weathering = xs.variable (default = 5e-3, description = 'Retreat rate by weathering, m/yr')
    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0 

    @xs.runtime(args = 'step_delta')
    def run_step(self,dt):
        [self.delta_damage, self.delta_elevation, self.supratide_i] =merge_xr_weathering_L.weathering_model_lognormal(dt, self.x, self.R_weathering, self.supra_elev, self.elevation, self.sea_level, self.dx, self.delta_elevation)
```
```python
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
```
```python
def fn_intidal_erosion(tide_H, E_max, z=[(-999)], param=[(-999)]):
    """ 
    Erosion law based on calibrated lognormal distribution.
    If lognormal parameters are not provided, a default distribution will be issued.
    If no elevation is queried, the shape of the function only will be issued.

    Input:
    tide_H: tidal range , m
    E_max: maximum rate of erosion to scale the erosion law, mm/yr
    optional:
    z: elevation above mean sea level, m, can be single value or array
    param: calibrated parameters of the lognormal distribution
    
    Return:
    E: erosion rate at the queried elevation(s) or erosion across the whole intertidal domain (same as E_ref)
    E_ref: reference erosion across the intertidal domain
    z_ref: intertidal elevation domain sampled

    """
    import numpy as np

    dz = 0.01   # step in elevation sampling, m

    # generate elevation samples covering 110% of intertidal domain
    z_min = -1.1*tide_H
    z_max =  1.1*tide_H
    z_ref = np.arange(z_min, z_max, dz)

    if param[0]==-999:
        # generate a default lognormal distribution fitting the intertidal domain
        mu=1.55
        sigma=0.7

        # Map x linearly to (0, 1], then to a canonical lognormal domain
        z_norm = (z_ref - z_min) / (z_max - z_min)          # [0, 1]
        z_norm = 1 - z_norm
        z_log  = z_norm * (np.exp(4 * sigma) - 1e-9) + 1e-9  # (0, exp(4σ)]
        
        # lognormal pdf
        E_ref = (1 / (z_log * sigma * np.sqrt(2 * np.pi))) * np.exp(-((np.log(z_log) - mu) ** 2) / (2 * sigma ** 2))
        E_ref = E_max * E_ref/E_ref.max()  # Scale to reference max erosion value

        # if there is no queried elevation, return an array of elevation and rates
        if np.sum(z)==-999:
            E = E_ref

        # if elevation is queried, interpolate from the curve
        else:
            z = np.asarray(z).ravel()
            E = np.interp(z, z_ref, E_ref)      # ← interp handles arrays natively
        
            # Zero out values outside the domain
            out_of_bounds = (z < np.min(z_ref)) | (z > np.max(z_ref))
            E[out_of_bounds] = 0.0

    else:
        mu = param[0]
        sigma = param[1]
        shift = param[2]

        # first calculate the full range of weathering across the intertidal zone 
        z_shifted = z_ref-shift   # shift z-coordinates (so they are all <0)

        # lognormal pdf
        E_ref = 1 / (-z_shifted * sigma * np.sqrt(2 * np.pi)) * np.exp(-((np.log(-z_shifted) - mu)**2) / (2 * sigma**2))
        E_ref = E_max * E_ref/np.max(E_ref)  # scale reference erosion curve

        # if there is no queried elevation, return an array of elevation and rates
        if np.sum(z)==-999:
            E = E_ref

        # if elevation is queried, interpolate from the curve
        else:
            if z<np.min(z_ref) or z>np.max(z_ref):
                E = 0    # set weathering rate to zero if it's outside of 110% of the intertidal domain
            else:
                E = np.interp(z,z_ref,E_ref)  # interpolate point value from reference curve


    return E
    # return E, E_ref, z_ref
```
## Notes