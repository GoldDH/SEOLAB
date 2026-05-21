# imports and aliases
import numpy as np                      # import numpy and create alias
import math
import pandas as pd

def fn_SL_pick(Time=500,sealevel='SL2016'):   
    '''
    Generate a sea level curve   
    Time        duration of the record, ka (default 500 ka)
    sealevel    type of sea level curve (default Spratt Lisiecki 2016):
                sine: sinusoidal curve
                Le2002: Lea et al. 2002
                Mi2005: Miller et al. 2005
                LR2005: Lisiecki and Raymo, 2005
                SL2016: Spratt and Lisiecki 2016
                We2020: Westerhold et al. 2020               
    '''  
    maxTime = Time[-1]  
    if sealevel=='sine':
        SL_rec = np.flip(np.sin((Time+25)/(5*np.pi))*60-60)
    else:
        if sealevel=='SL2016':
            df_SL = pd.read_csv("./SLcurves/SL_Spratt_Lisiecki_16.csv")  # import Spratt & Lisiecki, 2016
            df_SL.loc[0:5, 'Elevation, m'] = 0   # correct the spratt and lisiecki that goes to +8m at 0 ka
        elif sealevel=='We2020':
            df_SL = pd.read_csv("./SLcurves/SL_westerhold_et_al_20.csv") # import Westerhold, 2020
        elif sealevel=='Mi2005':
            df_SL = pd.read_csv("./SLcurves/SL_Miller_et_al_05.csv")     # import Miller et al., 2005, going back to 170Ma, too coarse for Pleistocene
        elif sealevel=='Le2002':
            df_SL = pd.read_csv("./SLcurves/SL_Lea_et_al_02.csv")        # import Lea et al., 2002
        elif sealevel=='LR2005':
            df_SL = pd.read_csv("./SLcurves/SL_Lisiecki_Raymo_05.csv")   # import Lisiecki & Raymo, 2005
        if maxTime > df_SL["Age, ka"].max():      # if Tmax is older than max age of record...
            maxTime = df_SL["Age, ka"].max()      # ... adapt Tmax to actual max age.    
        df_SL  = df_SL[( df_SL["Age, ka"] <= maxTime)]    # cut off SL older than max age
        SL_rec = np.flip( np.interp( Time, df_SL["Age, ka"].values, df_SL["Elevation, m"].values))
    return SL_rec


def fn_RSL(SL,Time,U):
    '''
    Generate a relative sea level curve
    SL        sea level
    Time      duration of the record, ka
    U         rock uplift (single value at the moment), m/kyr
    '''    
    RSL = np.flip(SL) + Time*U   
    return RSL


def fn_T_lastoccup(RSL, Time, Z_range):
    '''
    identify when sea level last occupied any elevation above sea level
    RSL     relative sea level
    Time    time coordinates of the record
    Z_range vertical coordinates of occupation
    '''
    T_lastoccup_Zr = np.zeros(Z_range.size)  # time of last occupation along Z-range for each test
    RSL_lastoccup  = Time*np.nan  # make a nan placeholder for sea level
    Tim_lastoccup  = Time*np.nan  # make a nan placeholder for time
    RSL_lastoccup[0] = RSL[0]     # insert the latest RSL elevation
    Tim_lastoccup[0] = Time[0]    # insert the youngest age
    LastHighestElev  = RSL[0]     # initiate HS identification
    for i in np.arange(Time.size-1)+1:   # loop through time
        if RSL[i]>LastHighestElev:       # if sea level is higher than the previous highest one
            RSL_lastoccup[i] = RSL[i]    # then save that sea level
            Tim_lastoccup[i] = Time[i]   # and its age
            LastHighestElev  = RSL[i]    # keep a copy of that to find the next highest elev
    RSL_LO_temp = RSL_lastoccup[~np.isnan(RSL_lastoccup[:])] # save elevation of last occupation w/out nan in a temp. variable
    Tim_LO_temp = Tim_lastoccup[~np.isnan(Tim_lastoccup[:])] # save time of last occupation w/out nan in a temp. variable
    for k in np.arange(Z_range.size):
        T_lastoccup_Zr[k] = Tim_LO_temp[np.abs(Z_range[k]-RSL_LO_temp).argmin()]  # find and save the closest age of last occupation for each elevation bin
    return T_lastoccup_Zr
    

def fn_highstandID(RSL, Time, T_lastoccup_Zr, Z_range, T_HS_gap=20):
    '''
    Identify Highstands
    RSL       relative sea level
    Time      duration of the record, ka
    T_HS_gap  minimum time gap between 
    '''                  
    Hstand_ages = []
    Hstand_elvs = []

    for j in np.arange(nTest):    
        Diff_occup = np.diff(T_lastoccup_Zr[:,j])
        index = np.flatnonzero(Diff_occup>T_Hstand_sep)
        Hstand_age = T_lastoccup_Zr[index,j]
        Hstand_elv = Z_range[index]
        Hstand_ages.append(Hstand_age)
        Hstand_elvs.append(Hstand_elv)

    #  create a map of elevation below lowstand

    Z_diff_Hstand = T_lastoccup_Zr.copy()*np.nan   # array for elevation below highstand
    Z_errr_Hstand = T_lastoccup_Zr.copy()*np.nan   # array for error in elevation below highstand
    for j in np.arange(nTest):
    #     Hstand_age = np.flip(Hstand_ages[j])
        Hstand_elv = np.flip(Hstand_elvs[j])
        counter = 0
        for i in np.arange(nZ_range-1,0,-1):
            if Z_range[i]<=0:
                break

            if Z_range[i]<= Hstand_elv[counter]:     # is elevation below Hstand at counter index?
                Z_diff_Hstand[i,j] = Hstand_elv[counter] - Z_range[i]  # then record how far below we are
                Z_errr_Hstand[i,j] = np.abs(Hstand_elv[counter] - Z_range[i])/ np.abs(Hstand_elv[counter])  # then record how far below we are
                if counter<Hstand_elv.size-1:        # is there some lower highstands left?
                    if Z_range[i]<= Hstand_elv[counter+1]:    # is elevation below the next lower Hstand?
                        counter = counter+1                   # then increase the counter
    return Hstand_ages, Hstand_elvs             


def fn_FindCoast(SL,X,Z):
    '''find index of first coastline along X'''
    ixcoast = np.argmax(Z>SL) # index of coast
    return ixcoast

