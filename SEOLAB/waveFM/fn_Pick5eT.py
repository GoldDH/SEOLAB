# imports and aliases
import numpy as np                      # import numpy and create alias
import math
import pandas as pd

def fn_Pick5eT(df,Age5e=120):   
    '''
    identify 5e (or similar) terrace in the dataframe of categorical terraces.
    Based on the dataframe produced by fn_CateogricalTerraces.py
    df          Dataframe of categorical terraces
    Age5e       Age of the last interglacial      
    '''  
    
    lo = Age5e-df['T_minAge']    
    hi = Age5e-df['T_maxAge']
    diff_mean = Age5e-df['T_meanAge']
    test_5e=np.array(lo*hi)    # multiply ages younger and older than high stands, negative value is straddler
    
    # Find the row index of the 5e equivalent terrace in the dataframe

    if np.any(test_5e<0):        # is a high stand bracketed by min and max ages?
        iT5e = int(np.array(np.where(test_5e<0)))
    else:                   # if no terrace straddles the highstand
                            # pick the one immediately younger
        iT5e = int(list(diff_mean).index(np.where(diff_mean>0, diff_mean,np.inf).min()))

    if np.abs(Age5e-df['T_meanAge'][iT5e])>30: # if difference in mean age to 5e is too large
        iT5e = np.nan      # remove the index.
    
    return iT5e