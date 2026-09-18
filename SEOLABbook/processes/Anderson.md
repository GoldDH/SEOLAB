# Anderson

## Overview

Wave erosion model based on Anderson (1999). Computes both downwearing of the platform and backwearing of horizontal cliff based on wave energy dissipation across the shallow water zone. Offshore wave power dissipates as it propagates shoreward; the residual power at the shoreline makes cliff retreat, while dissipated power across the platform makes vertical incision.

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `wave_height` | `xs.variable` | `in` | Offshore wave height (m) |
| `wave_period` | `xs.variable` | `in` | Offshore wave period (s) |
| `Bi` | `xs.variable` | `in` | Vertical erosion coefficient (m/J), default `2e-4` |
| `Bc` | `xs.variable` | `in` | Horizontal erosion coefficient (m/J), default `1e-5` |
| `P_0` | `xs.variable` | `in` | Energy dissipation rate in near-zero water depth, default `1e-5` |

*(All inherited variables from {doc}`ErosionModel <processes/marine>` are also available.)*

## Full code

```python
@xs.process
class Anderson(ErosionModel):

    """
    This is erosion model based on Anderson, 1999
    """
    
    wave_height = xs.variable()
    wave_period = xs.variable()

    # model parameters 
    Bi    = xs.variable(default = 2e-4, description = 'vertical erosion coeff', attrs = {'units':'m/J'})
    Bc    = xs.variable(default = 1e-5, description = 'horizontal erosion coeff', attrs = {'units':'m/J'})
    P_0   = xs.variable(default = 1e-5, description = 'energy spent if water is near 0m deep')
    P_res = xs.variable('x',intent = 'out')

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0
    
    @xs.runtime(args = 'step_delta')
    def run_step(self, dt):
        [self.delta_damage, self.delta_elevation, self.shoreline_i,self.P_res] = merge_xr_anderson.anderson_model(dt, self.x, self.elevation, self.wave_height, self.wave_period, self.Bi,
                                                                  self.Bc, self.P_0, self.sea_level, self.dx,
                                                                  self.wave_planation_depth)
```

```python
def anderson_model(dt, x, elevation, wave_height, wave_period, Bi, Bc, P_0, sea_level, dx, wave_planation_depth):

    # Calculate the wave characteristics 
    L = fn_wavelength(wave_period) # wavelength of swell
    E_w = fn_waveenergy(wave_height) # wave energy, kg/s2 (per unit length)
    V = fn_wavespeed(wave_period) # wave speed
    dwb = L / 2
    # dwb = 10
    P_off = fn_wavepower(E_w,V)

    # Initialization
    delta_elevation = np.zeros_like(elevation)
    delta_damage = np.zeros_like(elevation)
    
    # if np.max(elevation) > sea_level:  # check if any domain is emerged
    i_shoreline = np.argmax(elevation > sea_level - wave_planation_depth)

    h = sea_level - elevation    # water depth
    h[np.where(h < 0)] = 0         # no negative water depth
    
    P = P_0 * (np.exp(-4*h/dwb)) # potential power expense
    P[np.where(h < 0)] = 0      # no water, no power

    P_cum = sp.integrate.cumulative_trapezoid(P,x, initial = 0) # cumulative sum of all expedited energy
    P_res = P_off - P_cum                  # residual energy
    P_res[np.where(P_res < 0)] = 0         # all negative residuals to zero
    P[i_shoreline:]     = 0              # no erosive power landward

    if P_res[-1] == 0:                   # if the power residual reaches zero at some point
        P[np.argmax(P_res <= 0):] = 0    # set power to 0 where residual is 0
    
    # erosive power cannot be higher than the original wave power
    P[np.where(P > P_0)] = P_0

    I = Bi*P*dt                             # incision m/s
    delta_elevation -= I
    
    R_cliff = Bc * P_res[i_shoreline] * dt    # retreat of cliff
    delta_damage[i_shoreline] += R_cliff       # cumulative retreat

    return delta_damage, delta_elevation, i_shoreline, P
```