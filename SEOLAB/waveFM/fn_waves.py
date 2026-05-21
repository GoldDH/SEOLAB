# imports and aliases
import numpy as np                      # import numpy and create alias
import math

# functions to transform wave characteristics

def fn_wavelength(T):
    # define wavelength
    # T       wave period
    g = 9.81   # gravitational acceleration, m/s2
    L = (g*T**2)/(2*np.pi)  # wavelength in deepwater as a function of offshore wave period
    return L 

def fn_wavebase(L):
    # define depth to wavebase
    # L      wavelength
    hwb = L/2
    return hwb

def fn_waveenergy(H):
    # define wave energy density
    # H       wave height
    g = 9.81   # gravitational acceleration, m/s2
    rho = 1e3   # density of water, kg/m3
    E_w = (1/8) * rho * g * H**2    # energy density of waves kg/s2 (per unit length)
    return E_w

def fn_wavespeed(T):
    # define wavespeed
    # T     wave period
    g = 9.81   # gravitational acceleration, m/s2
    V = (g*T)/(2*np.pi)      # wave speed m/s (note that speed of wave group is half) 
    return V


def fn_wavepower(E,V):
    # define wave power
    # E     wave energy
    # V     wave speed
    P = E * V/2        # offshore power kg*m/s3 (using speed of wave group)
    return P
