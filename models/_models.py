import xsimlab as xs

from ..processes.grid import Grid
from ..processes.initial import InitialTopo

from ..processes.marine import(
    Simple,
    Anderson,
    Scape,
    Weathering
)
from ..processes.sl_curve import SLcurve
from ..processes.tectonics import Uplift
from ..processes.update_topo import Topography
from ..processes.subaerial import Cliff

model_simple_salt = xs.Model({
    "topo": Topography,
    "initZ": InitialTopo,
    "grid": Grid,
    "sea_level": SLcurve,
    "erosion_mode1":Simple,
    "erosion_mode2":Weathering,
    "Cliff": Cliff,
    "uplift": Uplift,
})

model_anderson_salt = model_simple_salt.update_processes({'erosion_mode1' : Anderson})
model_scape_salt = model_simple_salt.update_processes({'erosion_mode1' : Scape})

model_simple = model_simple_salt.drop_processes('erosion_mode2')
model_salt = model_simple_salt.drop_processes('erosion_mode1')
model_anderson = model_anderson_salt.drop_processes('erosion_mode2')
model_scape = model_scape_salt.drop_processes('erosion_mode2')