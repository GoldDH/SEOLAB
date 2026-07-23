# Grid

## Overview

Set the grid intervals and the spatial extent of model domain

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `dx` | `xs.variable` | `in` | distance between grid nodes |
| `length` | `xs.variable` | `in` | spatial extent of the model domain |

## Output Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `x` | `xs.index` | `out` | distance coordinates of the model |

## Full code

```python
@xs.process
class Grid:

    dx = xs.variable(static = True, description = 'distance between grid nodes', attrs = {"units":"m"})
    length = xs.variable(static = True, description = "spatial extent of the model domain", attrs={"units": "m"})
    x = xs.index("x") # this defines x as the coordinates name

    # Because this will be used in the beginning of the framework to set the model structure, this will be defined as an initializing process
    def initialize(self):
        self.x = np.arange(0, self.length, self.dx)
```

## Notes

Any additional notes, caveats, or references.
