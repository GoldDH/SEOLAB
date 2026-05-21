# imports and aliases
import numpy as np                      # import numpy and create alias
import pandas as pd
import math

def fn_FindTestVariables(E, Plt_Z, Plt_thc):
    
    '''
    Define how many simulations are needed to go through all variables
    
    parameters...
    '''
    
    # a first version will be clunky with lots of hard coded variable
    # there has to be an elegant way to do it better with a dictionary
    
    # add 1-dimension to 0-dimensional variables for later indexing.
    # it's a really ugly way to do it, but atm don't know any better (dict would do it.)

    nE = np.size(E)   # number of parameters
    if E.ndim ==0:
        E = np.expand_dims(E,axis=0)  # add dimension
        
    nPlt_Z = np.size(Plt_Z)   # number of parameters
    if Plt_Z.ndim ==0:
        Plt_Z = np.expand_dims(Plt_Z,axis=0)  # add dimension
    
    nPlt_thc = np.size(Plt_thc)   # number of parameters
    if Plt_thc.ndim ==0:
        Plt_thc = np.expand_dims(E,axis=0)  # add dimension
        
    nRuns = nE * nPlt_Z * nPlt_thc   # total number of runs
    
    # create an empty list for all parameter combinations that will be tested during the run 
    ExhumationList  = [0]*nRuns
    PlutonDepthList = [0]*nRuns
    PlutonThickList = [0]*nRuns
    RunList         = [0]*nRuns
    
        
    # run through the parameter list and attribute the combinations
    counter = 0
    
    for i1 in np.arange(nE):
        for i2 in np.arange(nPlt_Z):
            for i3 in np.arange(nPlt_thc):
                ExhumationList[counter]  = E[i1]
                PlutonDepthList[counter] = Plt_Z[i2]
                PlutonThickList[counter] = Plt_thc[i3]

                RunList[counter]        = counter+1
                counter = counter+1
                
    # create the parameter dataframe
    df_paramRuns = pd.DataFrame({'Run':RunList,                  'Exhumation rate':ExhumationList,
                                 'Pluton depth':PlutonDepthList, 'Pluton thickness':PlutonThickList})
   
    return df_paramRuns
        