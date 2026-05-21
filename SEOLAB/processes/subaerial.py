import xsimlab as xs
import numpy as np

from .grid import Grid
from .sl_curve import SLcurve
from .update_topo import Topography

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

    delta_elevation_cliff = xs.variable('x',intent = 'out', groups= 'de2')
    delta_elevation_correction = xs.variable('x', intent = 'out', groups = 'de2')

    delta_elevation = xs.group('de_erosion') # Only ErosionModel feeds this
    delta_damage = xs.group('Ecumul')

    x  = xs.foreign(Grid, 'x')
    dx = xs.foreign(Grid, 'dx')

    elevation = xs.foreign(Topography, 'elevation')

    wave_planation_depth = xs.foreign(SLcurve, 'wave_planation_depth')
    supra_elev           = xs.foreign(SLcurve, 'supra_elev')
    sea_level            = xs.foreign(SLcurve, 'sea_level')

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