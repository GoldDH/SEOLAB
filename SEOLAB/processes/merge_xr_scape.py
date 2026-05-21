# imports and aliases
import numpy as np                      # import numpy and create alias
import scipy as sp                      # import scipy
from scipy import integrate
import math
from ..waveFM.fn_waves import fn_wavelength, fn_wavebase, fn_waveenergy, fn_wavespeed, fn_wavepower
from ..waveFM.fn_sealevel import fn_FindCoast

def scape_model(Bc,dx,dt,H0,T,sea_level,X,Z, wave_planation_depth):
        
    '''
    Calculate wave erosion using the SCAPE model.
    
    Bc     Parameter for cliff strength and hydrodynamics, m^-9/4 s^-5/2 (using Bc=R^-1)
    dt     timestep, s
    H_0    offshore wave height, m
    T      offshore wave period
    delta_E_cum  tracker of cumulative cliff retreat
    SL     current sea level
    X      x-coordinates
    Z      topography along X
    '''
    
    SL = sea_level
    h = SL - Z               # water depth
    ixcoast = np.argmax(Z > sea_level - wave_planation_depth) # index of coastline, first emerged point
    h[np.where(h - wave_planation_depth < 0)] = 0     # set depth of 0 landward of the coast
    delta_elevation = Z * 0 # change in elevation, should be resetted every timestep
    delta_E_cum = np.zeros_like(Z)
    
    # physical parameters
    # L     = fn_wavelength(T)
    # E0   = fn_waveenergy(H)       # offshore enrgy
    V0   = fn_wavespeed(T)        # offshore wavespeed
    c_g0 = V0/2                   # deep water group velocity
    # P_0   = fn_wavepower(E0,V0)   # offshore power
    g       = 9.81
    
    # to avoid /0, we only run the calculations where water depth is greater than 0 (wet array is shorter than X). SHOULD USE NAN MAYBE?
    # keeping in mind that ocean is to the left, land is to the right
    #
    L   = (g*T**2)/(2*np.pi) * np.sqrt(np.tanh((4*np.pi**2*h[np.where(h>0)] )/(T**2*g)))     # adapted wave length to account for water depth, consider only depth>0
    c_w = (g*T)/(2*np.pi) * np.tanh((2*np.pi*h[np.where(h>0)])/(L))                          # wave celerity
    c_g = (0.5 + (2*np.pi*h[np.where(h>0)])/(L*np.sinh(4*np.pi*h[np.where(h>0)]/L))) * c_w   # group velocity
    # H   = np.sqrt((g*T)/(4*np.pi*c_g))      # Wave height // that was from the png file and probs wrong
    
    # shoaling coefficient
    Ks = np.sqrt(c_g0/c_g)
    
    # wave height in shallower water
    H_shallow = Ks*H0
    
    H = np.copy(H_shallow)
    H[np.where(H<H0)] = H0
    i_break = np.argmax(H>0.8*h[np.where(h>0)])-1         # index of first cell before breaking in wet array
    H_break = H[i_break]                                  # wave height at break point
    if wave_planation_depth > H_break:
        raise ValueError(
            f"wave_planation_depth ({wave_planation_depth:.3g} m) is deeper than "
            f"breaking wave height H_break ({float(H_break):.3g} m). "
            "Choose a smaller planation depth or adjust wave conditions."
        )
    S_surf  = h[i_break] / (X[ixcoast]-X[i_break])        # slope from coast to surf break

    # cliff retreat
    if np.max(Z)>SL:               # first check if any domain is emerged
        R_cliff = Bc * S_surf * ( H_break**(13/4) * T**(3/2) ) * dt  # retreat per time step, eq. 3 in Walkden and Hall (2005) with Bc=1/R
        delta_E_cum[ixcoast] = delta_E_cum[ixcoast] + R_cliff     # cumulative retreat

    return delta_E_cum, delta_elevation, ixcoast  # export relevant values