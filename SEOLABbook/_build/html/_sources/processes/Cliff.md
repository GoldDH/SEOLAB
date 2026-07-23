# Cliff

## Overview

Decision maker of how many cells of horizontal erosion should occur

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `C_cliff` | `xs.variable` | `in` | sensitivity of cliff height consideration |
| `delta_elevation` | `xs.group` | - | Amount of change in `elevation` |
| `delta_damage` | `xs.group` | - | Amount of change in `damage` |
| `x` | `xs.foreign` | `in` | Imported from {doc}`Grid <processes/Grid>` |
| `dx` | `xs.foreign` | `in` | Imported from {doc}`Grid <processes/Grid>` |
| `wave_planation_depth` | `xs.foreign` | `in` | Imported from {doc}`SLcurve <processes/SLcurve>` |
| `supra_elev` | `xs.foreign` | `in` | Imported from {doc}`SLcurve <processes/SLcurve>` |
| `sea_level` | `xs.foreign` | `in` | Imported from {doc}`SLcurve <processes/SLcurve>` |
| `elevation` | `xs.foreign` | `in` | Imported from {doc}`Topography <processes/Topography>` |

## In-out Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `damage` | `xs.variable` | `inout` | tracking of the damage |

## Output Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `delta_elevation_cliff` | `xs.variable` | `out` | Amount of change in `elevation` by cliff failure |
| `delta_elevation_correction` | `xs.variable` | `out` | To cancel out the `delta_elevation` from erosion models|

## Full code

```python
@xs.process
class Cliff:
    
    """
    This process is a control tower of erosion 
    Collect all delta_elevation (for possible diagnostics if desired)
    Collect cumulative erosion damage E_cum
    Use E_cum + topography to decide horizontal cliff retreat with talus consideration, and modify elevation accordingly
    """

    C_cliff = xs.variable(default = 0.0, description = 'sensitivity of cliff height consideration')
    damage = xs.variable('x', intent = 'inout', description = 'tracking of the damage')
    delta_elevation = xs.group('de_erosion') # Only ErosionModel feeds this
    delta_damage = xs.group('Ecumul')
    x  = xs.foreign(Grid, 'x')
    dx = xs.foreign(Grid, 'dx')
    wave_planation_depth = xs.foreign(SLcurve, 'wave_planation_depth')
    supra_elev           = xs.foreign(SLcurve, 'supra_elev')
    sea_level            = xs.foreign(SLcurve, 'sea_level')
    elevation = xs.foreign(Topography, 'elevation')

    delta_elevation_cliff = xs.variable('x',intent = 'out', groups= 'de2')
    delta_elevation_correction = xs.variable('x', intent = 'out', groups = 'de2')

    def initialize(self):
        self.delta_elevation_cliff      = self.x * 0
        self.delta_elevation_correction = self.x * 0

    def finalize_step(self):
        self.delta_elevation_cliff[:]       = 0.0
        self.delta_elevation_correction[:]  = 0.0

        tot_de = sum(de for de in self.delta_elevation)
        E_tot  = sum(der for der in self.delta_damage)

        shoreline = np.argmax(self.elevation > self.sea_level - self.wave_planation_depth)
        supratide = np.argmax(self.elevation > self.sea_level + self.supra_elev)

        # Cliff height consideration for talus.
        H_cliff = self.elevation[shoreline] - self.elevation[shoreline -1]
        K_talus = 1.0 / (1.0 + self.C_cliff * H_cliff)

        H_supracliff = self.elevation[supratide] - self.elevation[supratide -1]
        K_supratalus = 1.0 / (1.0 + self.C_cliff * H_supracliff)

        self.damage[shoreline] += E_tot[shoreline] * K_talus
        
        if supratide != shoreline:
            self.damage[supratide] += E_tot[supratide] * K_supratalus

        # Wave cut platform generation
        damage_shoreline = self.damage[shoreline]
        if damage_shoreline >= self.dx:
            n_dx = int(damage_shoreline / self.dx) 

            self.delta_elevation_cliff[shoreline: shoreline + n_dx] = (self.sea_level - self.wave_planation_depth) - self.elevation[shoreline: shoreline + n_dx]
            self.delta_elevation_correction[shoreline: shoreline + n_dx] = - tot_de[shoreline: shoreline + n_dx] # no erosion on cliff eroded surface 

            rem = self.damage[shoreline] - n_dx * self.dx
            self.damage[shoreline : shoreline + n_dx + 1] = 0
            self.damage[shoreline + n_dx] = rem

        # Cliff retreat by weathering
        damage_supratide = self.damage[supratide]
        if damage_supratide >= self.dx:
            n_dx = int(damage_supratide / self.dx)

            self.delta_elevation_cliff[supratide: supratide + n_dx] = (self.sea_level + self.supra_elev) - self.elevation[supratide: supratide + n_dx]
            self.delta_elevation_correction[supratide: supratide + n_dx] = - tot_de[supratide: supratide + n_dx] # no erosion on cliff eroded surface 
           
            rem = self.damage[supratide] - n_dx * self.dx
            self.damage[supratide : supratide + n_dx + 1] = 0
            self.damage[supratide + n_dx] = rem
```

## Notes

Any additional notes, caveats, or references.
