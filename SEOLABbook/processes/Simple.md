# Simple

## Overview

Wave erosion model assuming constant backwearing at the shoreline. The erosion damage accumulated per timestep is proportional to `Bc`, the offshore wave power (computed from `wave_height` and `wave_period`), and the timestep length.

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `wave_height` | `xs.variable` | `in` | offshore wave height in m |
| `wave_period` | `xs.variable` | `in` | offshore wave period in s |
| `Bc` | `xs.variable` | `in` | Erosion coefficient — converts wave power to shoreline retreat (m/yr) |

*(All inherited variables from {doc}`ErosionModel <processes/marine>` are also available.)*

## Full code

```python
@xs.process
class Simple(ErosionModel):
    
    wave_height = xs.variable()
    wave_period = xs.variable()
    Bc = xs.variable()

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0 
    
    @xs.runtime(args = 'step_delta')
    def run_step(self,dt):
        [self.delta_damage, self.delta_elevation, self.shoreline_i] = merge_xr_simple.simple_model(dt, self.x, self.Bc, self.elevation,self.wave_height,
                                                               self.wave_period,self.sea_level,self.dx,self.wave_planation_depth)
```

```python
def simple_model(dt, x, Bc_simple, elevation, wave_height, wave_period, sea_level, dx, wave_planation_depth):
    """
    This model simulates the most simple case of coastal erosion.
    The erosion rate will be proportional to the wave energy only.

    Parameters:
    Bc_simple : coefficient that converts the wave energy to the amount of erosion in length 
    elevation : elevation of topography, in profile
    U : uplift rate 
    """

    # Calculate the wave characteristics 
    E_w = fn_waveenergy(wave_height) # wave energy, kg/s2 (per unit length)
    V = fn_wavespeed(wave_period) # wave speed
    P_off = fn_wavepower(E_w,V)
    
    # Initialization    
    delta_elevation = np.zeros_like(elevation)
    delta_damage = np.zeros_like(elevation)
    
    i_shoreline = np.argmax(elevation > sea_level - wave_planation_depth)

    if i_shoreline <0:
        print('WARNING: Invalid shoreline or wavebase index, skipping erosion step.')
        return delta_damage, delta_elevation, i_shoreline # Do not modify if indices are invalid
        
    delta_damage[i_shoreline] += P_off * Bc_simple * dt
    
    return delta_damage, delta_elevation, i_shoreline
```

## Notes
