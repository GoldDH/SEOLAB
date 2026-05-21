# imports and aliases
import numpy as np                      # import numpy and create alias
import math


def fn_Zdiffusion(dt,SL,X,Z,fn_FindCoast,D=20):
    
    '''
    Calculate wave erosion using the Anderson '99 model. Modified to link the offshore energy to phisical wave characteristics.
    
    dt     time step
    X      x-coordinates
    Z      topography along X
    D      diffusion coefficient
    '''
    
    ixcoast = fn_FindCoast(SL,X,Z)
    
    dx = X[2]-X[1]           # horizontal spacing
    
    q  = - D * np.diff(Z)/dx   # flux between cells
    dz = - np.diff(q)/dx * dt
    Z[ixcoast:-1] = Z[ixcoast:-1]+dz[ixcoast-1:]
    
    return Z