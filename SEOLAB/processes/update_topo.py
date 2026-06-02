import xsimlab as xs

@xs.process
class Topography:
    """
    This process is for updating the terrace profile topography.
    """

    delta_elevation = xs.group('de')
    delta_elevation_cliff = xs.group('de2')
    
    elevation = xs.variable('x', intent = 'inout')

    # This will be used at each end of the timestep for updating the elevation, this will be defined as a finalize step
    def initialize(self):
        # Optional: ensure elevation is defined; should be set by InitialTopo
        pass

    def finalize_step(self):
        delta_elevation_tot = sum(de for de in self.delta_elevation)
        delta_elevation_cliff_tot = sum(de2 for de2 in self.delta_elevation_cliff)
        self.elevation += delta_elevation_tot + delta_elevation_cliff_tot
