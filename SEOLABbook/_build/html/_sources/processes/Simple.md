# Simple

## Overview

Wave erosion model assuming constant backwearing at the shoreline.

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `slope` | `xs.variable` | `in` | initial terrain slope |
| `slope2` | `xs.variable` | `in` | in case of slope break, you can set this differently with `slope` |
| `x` | `xs.foreign` | `in` | Imported from {doc}`Grid <processes/Grid>` |
| `length` | `xs.foreign` | `in` | Imported from {doc}`Grid <processes/Grid>` |

## Output Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `elevation` | `xs.foreign` | `out` | elevation of each point, Calculated once and export to {doc}`Topography <processes/Topography>` |
| `damage` | `xs.foreign` | `out` | damage(horizontal erosion) stored at the point |

## Full code

```python
@xs.process
class InitialTopo:
    """
    This will set the initial topography.
    """

    slope = xs.variable(static = True, default = 0.1, description = 'initial terrain slope')
    slope2 = xs.variable(static = True, default = 0.1, description = 'in case of slope break, shallower and gentler inner part')
    x = xs.foreign(Grid,"x")
    length = xs.foreign(Grid,'length')
    
    elevation = xs.foreign(Topography, 'elevation', intent = 'out', description = 'elevation of each point')
    damage = xs.foreign(Cliff,'damage',intent = 'out', description = 'damage(horizontal erosion) stored at the point')

    def initialize(self):
        elevation1 = self.x * self.slope
        elevation2 = self.x * self.slope2 + 1/3 * self.length * (self.slope - self.slope2)
        self.elevation = np.minimum(elevation1, elevation2)
        self.damage = self.x * 0
```

## Notes

Any additional notes, caveats, or references.
