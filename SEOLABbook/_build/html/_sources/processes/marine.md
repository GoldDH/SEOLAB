# ErosionModel

## Overview

Base class for every erosion model. It helps to ensure every erosion model to have same structure and compatible with SEOLAB framework workflow.

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `x` | `xs.foreign` | `in` | Spatial coordinate array — from {doc}`Grid <processes/Grid>`|
| `dx` | `xs.foreign` | `in` | Grid spacing — from {doc}`Grid <processes/Grid>`|
| `sea_level` | `xs.foreign` | `in` | Current sea level — from {doc}`SLcurve <processes/SLcurve>`|
| `elevation` | `xs.foreign` | `in` | Current elevation profile — from {doc}`Topography <processes/Topography>`|
| `wave_planation_depth` | `xs.foreign` | `in` | Wave base depth below sea level — from {doc}`SLcurve <processes/SLcurve>`|
| `supra_elev` | `xs.foreign` | `in` | Elevation above sea level affected by weathering — from {doc}`SLcurve <processes/SLcurve>`|

## Output Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `delta_elevation` | `xs.variable(groups)` | `out` | elevation change at each gridd node this timestep, Calculated once and export to {doc}`Topography <processes/Topography>` |
| `delta_damage` | `xs.variable(groups)` | `out` | horizontal damage at each grid node — collected by {doc}`Cliff <processes/Cliff>` |
| `shoreline_i` | `xs.variable` | `out` | Index of the shoreline position — used by wave erosion models|
| `supratide_i` | `xs.variable` | `out` | Index of the supratidal zone upper limit — used by weathering models|

## Full code

```python
@xs.process
class ErosionModel:
    """
    This will set values for common parameters and used for defining the working rules of erosion models
    """

    delta_elevation = xs.variable('x',intent = 'out', groups = ('de', 'de_erosion'))
    delta_damage = xs.variable('x', intent = 'out',groups = 'Ecumul')
    shoreline_i = xs.variable(intent = 'out')
    supratide_i = xs.variable(intent = 'out')

    x = xs.foreign(Grid,'x')
    dx = xs.foreign(Grid, 'dx')
    sea_level = xs.foreign(SLcurve, 'sea_level')
    elevation = xs.foreign(Topography, "elevation")
    wave_planation_depth = xs.foreign(SLcurve, 'wave_planation_depth')
    supra_elev = xs.foreign(SLcurve, 'supra_elev')

    def initialize(self):
        self.delta_elevation = self.x * 0

    @xs.runtime(args='step_delta')
    def run_step(self,dt):
        raise NotImplementedError("This is the base process, rather choose right model you want to test")
```

## Notes