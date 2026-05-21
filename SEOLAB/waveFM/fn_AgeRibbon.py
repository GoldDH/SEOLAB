# imports and aliases
import numpy as np                      # import numpy and create alias
import math

def fn_AgeRibbon(X, Z, RSL, Time, T_lastoccup_Zr, Z_range, W_ribbon=40):
    
    '''
    Visualization function
    Create a 2D array with a ribbon of ages of last occupation by sea level
    Will be used when plotting topography
    
    X             horizontal coordinates
    Z             topography
    RSL           relative sea level
    Time          duration of the record, ka (default 500 ka)
    Z_range       vertical array to check occupation, shared across plots
    W_ribbon  width of the age ribbon  
    '''
    
    dx = X[1]-X[0]

    S_ave, _ = np.polyfit(X, Z, 1)   # get average linear slope of the landscape place the 'age ribbon'
    
    # create an offset topography
    i_offset = int(np.ceil((np.sin(np.arctan(S_ave))*W_ribbon)/dx*1000)) # how many indices of offset
    Z_offset = Z - np.cos(np.arctan(S_ave))*W_ribbon  # place a dropped topography to outline the ribbon
    Z_offset[i_offset:-1]     = Z[0:-(i_offset+1)] - np.cos(np.arctan(S_ave))*W_ribbon # shift the dropped topography proportionally to slope
    T_lastoccup_paint   = np.transpose(np.tile(T_lastoccup_Zr[:],(X.size,1))) # make a matrix in distance/elevation w/ age for one run
    for i in np.arange(X.size):
        T_lastoccup_paint[np.where(Z_range>Z[i]),i] = np.nan
        T_lastoccup_paint[np.where(Z_range<Z_offset[i]),i] = np.nan
    
    return T_lastoccup_paint