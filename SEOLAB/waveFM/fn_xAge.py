# imports and aliases
import numpy as np                      # import numpy and create alias
import math

def fn_xAge(Age_Z,X,Z,Z_range):
    
    '''
    Attribute an age of last occupation along X-coordinates
    
    X             horizontal coordinates
    Z             topography
    Z_range       vertical array to on which vertical ages are distributed
    
    '''

    dZ = Z_range[1]-Z_range[0]
    X_age = np.zeros_like(X)  # deifne an array for age along X
    for i in np.arange(X.size):  # loop through the x-coordinates
        diffZ = Z_range+dZ/2 - Z[i]   # compute difference between local elevation and elev range
        i_min_diff = np.where(diffZ>0, diffZ, np.inf).argmin()   # find the index of the largest positve value (i.e. next range elevation just above local topography).
        X_age[i] = Age_Z[i_min_diff]  # attribute age from elevation range to x position
        
    return X_age