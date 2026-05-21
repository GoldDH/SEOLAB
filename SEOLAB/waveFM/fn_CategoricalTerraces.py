# imports and aliases
import numpy as np                      # import numpy and create alias
import pandas as pd
import math
from .fn_xAge   import fn_xAge


def fn_CategoricalTerraces(Age_Z, X, Z, Z_range, X_age, TimeStmp, S_thres=0.01, W_thres=150, Vert_thres=10, Horz_thres=350):
    
    '''
    Identify discrete terraces based on arbitrary criteria
    
    Age_Z         age of last occupation along a range of elevations
    X             horizontal coordinates
    Z             topography
    Z_range       vertical array to check occupation, shared across plots
    fn_xAge       function to identify age along X
    S_thres       slope threshold below which terrace is recognized
    W_thres       width threshold above which terrace is recognized
    Vert_thres    vertical separation threshold above which a new terrace starts
    Horz_thres    horizontal separation beyond which a new terrace starts
    '''
    
    dx = X[1]-X[0]                  # horizontal step dx
    S  = np.gradient(Z,dx)                        # slope
    
#     X_age = fn_xAge(Age_Z,X,Z,Z_range)         # attribute age to each x coordinate
    
    index = np.squeeze(np.where(S<S_thres))   # index of all points below slope threshold
    
    # create arrays
    Vert_step  = np.zeros(index.size-1)
    Horz_step  = np.zeros(index.size-1)
    terrace_id = np.zeros(index.size)

    # identify the individual terraces
    counter = 0   # set a counter to label the terraces
    for i in np.arange(index.size-1):     # loop through coordinates where slope is below a threshold
        terrace_id[i] = int(counter)   # label terrace point
        Vert_step[i]  = np.abs(Z[index[i+1]]-Z[index[i]]) # vertical step to the next terrace
        Horz_step[i]  = np.abs(X[index[i+1]]-X[index[i]] ) # horizontal step to the next terrace

        if Vert_step[i]>Vert_thres or Horz_step[i]>Horz_thres:
            counter=counter+1     # switch to next terrace id if any threshold is exceeded

    terrace_id = terrace_id[1:-1]   # clip the first and last terrace points
    index      = index[1:-1]        # clip the first and last terrace points
    
    # summarize the data in a pandas dataframe
    # improvements:
    # remove small terraces
    # lump segmented terraces in a continuous updated index

    # create arrays
    T_width = np.zeros(int(terrace_id.max()))
    T_meanZ = np.zeros(int(terrace_id.max()))
    T_minmaxZ = np.zeros([int(terrace_id.max()),2])
    T_meanAge = np.zeros(int(terrace_id.max()))
    T_minmaxAge = np.zeros([int(terrace_id.max()),2])
    index_archive = index
    
    for i in np.arange(int(terrace_id.max())):
        Xcoords = X[index[np.where(terrace_id==i+1)]]   # x coordinates for terrace i
        T_width[i] = Xcoords.max()-Xcoords.min()+dx
        ZT      = Z[index[np.where(terrace_id==i+1)]]   # elevations for terrace i
        AgeT    = X_age[index[np.where(terrace_id==i+1)]]   # ages on terrace i
        T_meanZ[i] = np.mean(ZT)
        T_minmaxZ[i,0]   = ZT.min()
        T_minmaxZ[i,1]   = ZT.max()
        T_meanAge[i]     = np.mean(AgeT)
        T_minmaxAge[i,0] = AgeT.min()
        T_minmaxAge[i,1] = AgeT.max()
        
    # create dataframe
    df_T = pd.DataFrame({'Width':T_width,
                         'T_meanZ':T_meanZ,    'T_minZ':T_minmaxZ[:,0],    'T_maxZ':T_minmaxZ[:,1],     'T_diffZ':T_minmaxZ[:,1]-T_minmaxZ[:,0],
                         'T_meanAge':T_meanAge,'T_minAge':T_minmaxAge[:,0],'T_maxAge':T_minmaxAge[:,1], 'T_diffAge':T_minmaxAge[:,1]-T_minmaxAge[:,0]})
    df_T.timestamp = TimeStmp
    
    return df_T, index, terrace_id