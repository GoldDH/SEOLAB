# imports and aliases
import numpy as np                      # import numpy and create alias
import scipy as sp                      # import scipy
from scipy import integrate
import math
from .fn_waves import fn_wavelength, fn_wavebase, fn_waveenergy, fn_wavespeed, fn_wavepower

def fn_buzzsaw(Bc,dt,H,T,R_cum,SL,X,Z):
        
    '''
    Calculate wave erosion using a barebone buzzsaw that depends on offshore wave energy only.
    
    Bc     horizontal erosion coeff. (from W to m/s)
    dt     timestep, s
    H      wave height, m
    T      offshore wave period
    R_cum  tracker of cumulative cliff retreat
    SL     current sea level
    X      x-coordinates
    Z      topography along X
    '''
    
    dx = X[2]-X[1] 				# horizontal spacing
    
    # physical parameters
    L     = fn_wavelength(T)
    E_off = fn_waveenergy(H)
    V     = fn_wavespeed(T)
    P_off = fn_wavepower(E_off,V)

    if np.max(Z)>SL:               # first check if there is a coast
        ixcoast = np.argmax(Z>SL)   # index of coast
        R_cliff = Bc * P_off       # retreat of cliff m/s
        R_cum[ixcoast] = R_cum[ixcoast] + R_cliff  # cumulative retreat

        if R_cum[ixcoast] >= dx: # cum R_cliff over one dx
            R_nx = math.floor(R_cum[ixcoast]/dx)      # how many cells of retreat, round down, save as integer
            Z[ixcoast : ixcoast+R_nx] = SL-0.1          # collapse the cliff and bring elevation 1 m below sea level 
            R_cum[ixcoast]  = R_cum[ixcoast]-R_nx*dx  # restore counter to <1
    
    return R_cum, Z  # export relevant values