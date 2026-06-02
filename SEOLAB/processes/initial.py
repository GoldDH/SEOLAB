import xsimlab as xs
import numpy as np

from .grid import Grid
from .update_topo import Topography
from .subaerial import Cliff

@xs.process
class InitialTopo:
    """
    This will set the initial topography.
    """

    slope = xs.variable(static = True, default = 0.1, description = 'initial terrain slope')
    slope2 = xs.variable(static = True, default = 0.1, description = 'in case of slope break, shallower and gentler inner part')
    x = xs.foreign(Grid,"x")
    length = xs.foreign(Grid,'length')
    
    elevation = xs.foreign(Topography, 'elevation', intent = 'out')
    damage = xs.foreign(Cliff,'damage',intent = 'out')

    def initialize(self):
        elevation1 = self.x * self.slope
        elevation2 = self.x * self.slope2 + 1/3 * self.length * (self.slope - self.slope2)
        self.elevation = np.minimum(elevation1, elevation2)
        self.damage = self.x * 0