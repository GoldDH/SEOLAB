# imports and aliases
import numpy as np  
import math

def fn_Zsmooth(Z, kernel_size=5):
    
    '''
    Visualization function
    Plots a profile from modeled topography showing age of last occupation
    
    Z             topography
    kernel        size of smoothing kernel, default = 5
    '''
    
    kernel  = np.ones(kernel_size) / kernel_size
    Zsmooth = np.convolve(Z, kernel, mode='same')       # smooth with a simple kernel
    
    return Zsmooth