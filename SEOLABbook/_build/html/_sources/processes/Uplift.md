# Uplift

## Overview

Uplift (or subsidence) of whole domain

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `U` | `xs.variable` | `in` | Uplift rate in (mm / yr) |
## Output Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `delta_elevation` | `xs.variable` | `out` | Amount of change in `elevation` |

## Full code

```python
@xs.process
class Uplift:
    U = xs.variable(description = 'Uplift rate in (mm / yr)') 
    delta_elevation = xs.variable('x', intent = 'out', groups = 'de')

    @xs.runtime(args = 'step_delta')
    def run_step(self, dt):
        self.delta_elevation = (self.U * 0.001) * dt
```

## Notes

Any additional notes, caveats, or references.
