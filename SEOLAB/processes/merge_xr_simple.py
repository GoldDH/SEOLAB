import numpy as np
from SEOLAB.functions.fn_waves import *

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
    E_w = fn_waveenergy(wave_height) # wave energy, kg/s2 (per unit length)
    V = fn_wavespeed(wave_period) # wave speed
    P_off = fn_wavepower(E_w,V)
    
    # Initialization    
    delta_elevation = np.zeros_like(elevation)
    delta_damage = np.zeros_like(elevation)
    
    i_shoreline = np.argmax(elevation > sea_level - wave_planation_depth)

    if i_shoreline <0:
        print('WARNING: Invalid shoreline or wavebase index, skipping erosion step.')
        return delta_damage, delta_elevation, i_shoreline # Do not modify if indices are invalid
        
    # delta_damage[i_shoreline] += Bc_simple * dt # for easier use, at the moment
    delta_damage[i_shoreline] += P_off * Bc_simple * dt
    
    return delta_damage, delta_elevation, i_shoreline