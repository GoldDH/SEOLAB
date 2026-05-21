# imports and aliases
import numpy as np                      # import numpy and create alias
import scipy as sp                      # import scipy
from scipy import integrate
import math
from .fn_waves import fn_wavelength, fn_wavebase, fn_waveenergy, fn_wavespeed, fn_wavepower

def fn_wave_erosion_anderson_v3(Bi,Bc,K_dis,dt,H,T,R_cum,SL,X,Z):
    
    '''
    Calculate wave erosion using the Anderson '99 model. Modified to link the offshore energy to phisical wave characteristics.
    
    Bi     vertical erosion coeff. (from W to m/s)
    Bc     horizontal erosion coeff. (from J to m/s)
    K_dis  power dissipation coefficient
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
    hwb   = fn_wavebase(L)
    E_wv  = fn_waveenergy(H)
    V     = fn_wavespeed(T)
    P_off = fn_wavepower(E_wv,V)
    
    if np.max(Z)>SL:                # check if any domain is emerged
        ixcoast = np.argmax(Z>SL)   # index of coast
        
    h = SL-Z                    # water depth
    h[np.where(h<0)] = 0        # no negative water depth
    
    E_in = P_off*dt   # energy entering the system at each timestep
    
    E_base = (2/V) * K_dis * (np.exp(-4*h/hwb) )     # potential energy expense, modified Eq. 2 w/ div. by wave group speed [V/2]
    E_base[np.where(h==0)] = 0                       # no power where no water   
    E_cum = sp.integrate.cumtrapz(E_base, X, initial=1) # cumulative sum of all expendited energy along x
    E_res = E_in - E_cum ;              # residual energy along x (for the current timestep)
    E_res[np.where(E_res<0)] = 0 ;      # all negative residuals to zero
    E_eff = np.minimum(E_base, E_res)   # effective available energy for vertical incision (i.e. runs out with E_res)

    I = Bi*E_eff/dt        # incision m/s   Eq. 2

    # cliff retreat
    if np.max(Z)>SL:               # first check if any domain is emerged
        R_cliff = Bc * E_res[ixcoast]/dt         # retreat of cliff m/s, modified Eq. 8 to deal with Power
        R_cum[ixcoast] = R_cum[ixcoast] + R_cliff  # cumulative retreat

        if R_cum[ixcoast] >= dx: # cum R_cliff over one dx
            R_nx = math.floor(R_cum[ixcoast]/dx)      # how many cells of retreat, round down and save as integer
            Z[ixcoast : ixcoast+R_nx] = SL-0.1          # collapse the cliff and bring elevation 0.1 m below sea level 
            R_cum[ixcoast]  = R_cum[ixcoast]-R_nx*dx  # restore counter to <1
    
    Z = Z - I*dt   # vertical erosion

    return R_cum, Z  # export relevant values