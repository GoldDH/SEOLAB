import numpy as np
import scipy as sp
from ..functions.fn_waves import fn_wavelength, fn_wavebase, fn_waveenergy, fn_wavespeed, fn_wavepower


def anderson_model(dt, x, elevation, wave_height, wave_period, Bi, Bc, P_0, sea_level, dx, wave_planation_depth):

    # Calculate the wave characteristics 
    L = fn_wavelength(wave_period) # wavelength of swell
    E_w = fn_waveenergy(wave_height) # wave energy, kg/s2 (per unit length)
    V = fn_wavespeed(wave_period) # wave speed
    dwb = L / 2
    # dwb = 10
    P_off = fn_wavepower(E_w,V)

    # Initialization
    delta_elevation = np.zeros_like(elevation)
    delta_damage = np.zeros_like(elevation)
    
    # if np.max(elevation) > sea_level:  # check if any domain is emerged
    i_shoreline = np.argmax(elevation > sea_level - wave_planation_depth)

    h = sea_level - elevation    # water depth
    h[np.where(h < 0)] = 0         # no negative water depth
    
    P = P_0 * (np.exp(-4*h/dwb)) # potential power expense
    P[np.where(h < 0)] = 0      # no water, no power

    P_cum = sp.integrate.cumulative_trapezoid(P,x, initial = 0) # cumulative sum of all expedited energy
    P_res = P_off - P_cum                  # residual energy
    P_res[np.where(P_res < 0)] = 0         # all negative residuals to zero
    P[i_shoreline:]     = 0              # no erosive power landward

    if P_res[-1] == 0:                   # if the power residual reaches zero at some point
        P[np.argmax(P_res <= 0):] = 0    # set power to 0 where residual is 0
    
    # erosive power cannot be higher than the original wave power
    P[np.where(P > P_0)] = P_0

    I = Bi*P*dt                             # incision m/s
    delta_elevation -= I
    
    R_cliff = Bc * P_res[i_shoreline] * dt    # retreat of cliff
    delta_damage[i_shoreline] += R_cliff       # cumulative retreat

    return delta_damage, delta_elevation, i_shoreline, P