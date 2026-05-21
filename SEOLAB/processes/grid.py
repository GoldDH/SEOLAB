import xsimlab as xs
import numpy as np

@xs.process
class Grid:
    """
    This will set up the spatial grid of the model.
    """
    dx = xs.variable(static = True, description = 'distance between grid nodes', attrs = {"units":"m"})
    length = xs.variable(static = True, description = "spatial extent of the model domain", attrs={"units": "m"})
    x = xs.index("x") # this defines x as the coordinates name

    # Because this will be used in the beginning of the framework to set the model structure, this will be defined as an initializing process
    def initialize(self):
        self.x = np.arange(0, self.length, self.dx)