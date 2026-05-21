import xsimlab as xs

from .grid import Grid
from .update_topo import Topography
from .sl_curve import SLcurve

from . import merge_xr_simple, merge_xr_anderson, merge_xr_weathering, merge_xr_scape, merge_xr_weathering_L

@xs.process
class ErosionModel:
    """
    This will set values for common parameters and used for defining the working rules of erosion models
    """

    delta_damage = xs.variable('x', intent = 'out',groups = 'Ecumul')
    shoreline_i = xs.variable(intent = 'out')
    supratide_i = xs.variable(intent = 'out')

    x = xs.foreign(Grid,'x')
    dx = xs.foreign(Grid, 'dx')
    sea_level = xs.foreign(SLcurve, 'sea_level')
    elevation = xs.foreign(Topography, "elevation")
    delta_elevation = xs.variable('x',intent = 'out', groups = ('de', 'de_erosion'))
    wave_planation_depth = xs.foreign(SLcurve, 'wave_planation_depth')
    supra_elev = xs.foreign(SLcurve, 'supra_elev')

    def initialize(self):
        self.delta_elevation = self.x * 0

    @xs.runtime(args='step_delta')
    def run_step(self,dt):
        raise NotImplementedError("This is the base process, rather choose right model you want to test")

@xs.process
class Simple(ErosionModel):
    
    wave_height = xs.variable()
    wave_period = xs.variable()
    Bc_simple = xs.variable() # converts wave power to the amount of shoreline retreat

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0 
    
    @xs.runtime(args = 'step_delta')
    def run_step(self,dt):
        [self.delta_damage, self.delta_elevation, self.shoreline_i] = merge_xr_simple.simple_model(dt, self.x, self.Bc_simple, self.elevation,self.wave_height,
                                                               self.wave_period,self.sea_level,self.dx,self.wave_planation_depth)

@xs.process
class Scape(ErosionModel):
    """
    This is erosion model calculating wave energy dissipation based on average platform slope (Walkden and Hall, 2005)
    """

    wave_height = xs.variable()
    wave_period = xs.variable()

    # model parameters
    Bc = xs.variable(description = 'Parameter for cliff strength and hydrodynamics. Higher value makes faster retreat')

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0

    @xs.runtime(args = 'step_delta')
    def run_step(self, dt):
        [self.delta_damage, self.delta_elevation, self.shoreline_i] = merge_xr_scape.scape_model(self.Bc, self.dx, dt, self.wave_height, self.wave_period, self.sea_level, self.x, self.elevation,self.wave_planation_depth)

@xs.process
class Anderson(ErosionModel):

    """
    This is erosion model based on Anderson, 1999
    """
    
    wave_height = xs.variable()
    wave_period = xs.variable()

    # model parameters 
    Bi    = xs.variable(default = 2e-4, description = 'vertical erosion coeff', attrs = {'units':'m/J'})
    Bc    = xs.variable(default = 1e-5, description = 'horizontal erosion coeff', attrs = {'units':'m/J'})
    P_0   = xs.variable(default = 1e-5, description = 'energy spent if water is near 0m deep')
    P_res = xs.variable('x',intent = 'out')

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0
    
    @xs.runtime(args = 'step_delta')
    def run_step(self, dt):
        [self.delta_damage, self.delta_elevation, self.shoreline_i,self.P_res] = merge_xr_anderson.anderson_model(dt, self.x, self.elevation, self.wave_height, self.wave_period, self.Bi,
                                                                  self.Bc, self.P_0, self.sea_level, self.dx,
                                                                  self.wave_planation_depth)
                                                                  
@xs.process
class Weathering(ErosionModel):
    """
    This is erosion model which makes only vertical erosion
    """
    R_weathering = xs.variable (default = 5e-3, description = 'Retreat rate by weathering, m/yr')
    supra_elev = xs.foreign(SLcurve,'supra_elev')

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0 

    @xs.runtime(args = 'step_delta')
    def run_step(self,dt):
        [self.delta_damage, self.delta_elevation, self.supratide_i] = merge_xr_weathering.weathering_model(dt, self.x, self.R_weathering, self.supra_elev, self.elevation, self.sea_level, self.dx, self.delta_elevation)

@xs.process
class Weathering_lognormal(ErosionModel):
    """
    This is erosion model which makes only vertical erosion
    The erosion rate is based on (L. Malatesta, 2026)
    """

    R_weathering = xs.variable (default = 5e-3, description = 'Retreat rate by weathering, m/yr')
    supra_elev = xs.foreign(SLcurve,'supra_elev')

    def initialize(self):
        self.delta_elevation = self.x * 0
        self.delta_damage = self.x * 0 

    @xs.runtime(args = 'step_delta')
    def run_step(self,dt):
        [self.delta_damage, self.delta_elevation, self.supratide_i] =merge_xr_weathering_L.weathering_model_lognormal(dt, self.x, self.R_weathering, self.supra_elev, self.elevation, self.sea_level, self.dx, self.delta_elevation)