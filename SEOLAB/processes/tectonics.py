import xsimlab as xs
import numpy as np
import xarray as xr

@xs.process
class Uplift:
    U = xs.variable(description = 'Uplift rate in (mm / yr)') 
    delta_elevation = xs.variable('x', intent = 'out', groups = 'de')

    @xs.runtime(args = 'step_delta')
    def run_step(self, dt):
        self.delta_elevation = (self.U * 0.001) * dt