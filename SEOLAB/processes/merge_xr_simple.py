import numpy as np
from ..waveFM.fn_waves import fn_wavelength, fn_wavebase, fn_waveenergy, fn_wavespeed, fn_wavepower

def simple_model(dt, x, Bc_simple, elevation, wave_height, wave_period, sea_level, dx, wave_planation_depth):
    """
    This model simulates the most simple case of coastal erosion.
    The erosion rate will be proportional to the wave energy only.

    Parameters:
    Bc_simple : coefficient that converts the wave energy to the amount of erosion in length 
    elevation : elevation of topography, in profile
    U : uplift rate 
    """

    # Calculate the wave characteristics 
    # L = fn_wavelength(wave_period) # wavelength of swell
    # E_w = fn_waveenergy(wave_height) # wave energy, kg/s2 (per unit length)
    # V = fn_wavespeed(wave_period) # wave speed
    # P_off = fn_wavepower(E_w,V)
    
    # Initialization    
    delta_elevation = np.zeros_like(elevation)
    delta_E_cum = np.zeros_like(elevation)
    
    i_shoreline = np.argmax(elevation > sea_level - wave_planation_depth)

    if i_shoreline <0:
        print('WARNING: Invalid shoreline or wavebase index, skipping erosion step.')
        return delta_E_cum, delta_elevation, i_shoreline # Do not modify if indices are invalid
        
    delta_E_cum[i_shoreline] += Bc_simple * dt
    
    return delta_E_cum, delta_elevation, i_shoreline