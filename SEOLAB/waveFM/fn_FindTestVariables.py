# imports and aliases
import numpy as np                      # import numpy and create alias
import pandas as pd
import math

def fn_FindTestVariables(paramCom, paramMod):
    
    '''
    Define how many simulations are needed to go through all variables
    
    paramCom    common parameters
    paramMod    model-specific parameters
    '''
    
    # a first version will be clunky with lots of hard coded variable
    # there has to be an elegant way to do it better with a dictionary
    
    # addd 1-dimension to 0-dimensional variables for later indexing.
    # it's a really ugly way to do it, but atm don't know any better (dict would do it.)
    WaveHeight  = paramCom.WaveHeight
    nWaveHeight = np.size(WaveHeight)
    if WaveHeight.ndim == 0:
        WaveHeight = np.expand_dims(WaveHeight,axis=0)
        
    WavePeriod  = paramCom.WavePeriod
    nWavePeriod = np.size(WavePeriod)
    if WavePeriod.ndim == 0:
        WavePeriod = np.expand_dims(WavePeriod,axis=0)
    
    Uplift  = paramCom.Uplift
    nUplift = np.size(Uplift)
    if Uplift.ndim == 0:
        Uplift = np.expand_dims(Uplift,axis=0)
        
    D  = paramCom.D
    nD = np.size(D)
    if D.ndim == 0:
        D = np.expand_dims(D,axis=0)
    
    testC = nWaveHeight*nWavePeriod*nUplift*nD  # number of runs due to common parameters
    
    if paramMod.name=='Anderson':
        Bc = paramMod.Bc
        nBc   = np.size(Bc)
        if Bc.ndim == 0:
            Bc = np.expand_dims(Bc,axis=0)   
        Bi = paramMod.Bi
        nBi   = np.size(Bi)
        if Bi.ndim == 0:
            Bi = np.expand_dims(Bi,axis=0)   
        Kdis  = paramMod.Kdis
        nKdis = np.size(Kdis)
        if Kdis.ndim == 0:
            Kdis = np.expand_dims(Kdis,axis=0)
        testM = nBc*nBi*nKdis     # number of runs due to model-specific parameters
        
    elif paramMod.name=='SCAPE':
        Bc = paramMod.Bc
        nBc = np.size(Bc)
        if Bc.ndim == 0:
            Bc = np.expand_dims(Bc,axis=0)
        testM = nBc
        
    elif paramMod.name=='Buzz':
        Bc = paramMod.Bc
        nBc   = np.size(Bc)
        if Bc.ndim == 0:
            Bc = np.expand_dims(Bc,axis=0)
        testM = nBc
        
    nRuns = testC*testM
    
    # create an empty list for all parameter combinations that will be tested during the run 
    WaveHeightList = [0]*nRuns
    WavePeriodList = [0]*nRuns
    UpliftList     = [0]*nRuns
    DList          = [0]*nRuns
    ModNameList    = [0]*nRuns
    RunList        = [0]*nRuns
    if paramMod.name=='Anderson':
        BcList   = [0]*nRuns
        BiList   = [0]*nRuns
        KdisList = [0]*nRuns
    elif paramMod.name=='SCAPE':
        BcList = [0]*nRuns
    elif paramMod.name=='Buzz':
        BcList   = [0]*nRuns

        
    # run through the parameter list and attribute the combinations
    counter = 0
    
    if paramMod.name=='Anderson':
        for i1 in np.arange(nWaveHeight):
            for i2 in np.arange(nWavePeriod):
                for i3 in np.arange(nUplift):
                    for i4 in np.arange(nD):
                        for i5 in np.arange(nBc):
                            for i6 in np.arange(nBi):
                                for i7 in np.arange(nKdis):
                                    WaveHeightList[counter] = WaveHeight[i1]
                                    WavePeriodList[counter] = WavePeriod[i2]
                                    UpliftList[counter]     = Uplift[i3]
                                    DList[counter]          = D[i4]
                                    BcList[counter]         = Bc[i5]
                                    BiList[counter]         = Bi[i6]
                                    KdisList[counter]       = Kdis[i7]
                                    ModNameList[counter]    = 'Anderson'
                                    RunList[counter]        = counter+1
                                    counter = counter+1
        # create the parameter dataframe
        df_paramRuns = pd.DataFrame({'Run':RunList,               'ModelName':ModNameList,
                                     'WaveHeight':WaveHeightList, 'WavePeriod':WavePeriodList,
                                     'Uplift':UpliftList,         'D':DList,
                                     'Bc':BcList,                 'Bi':BiList,
                                     'Kdis':KdisList})
        
    elif paramMod.name=='SCAPE':
        for i1 in np.arange(nWaveHeight):
            for i2 in np.arange(nWavePeriod):
                for i3 in np.arange(nUplift):
                    for i4 in np.arange(nD):
                        for i5 in np.arange(nBc):
                            WaveHeightList[counter] = WaveHeight[i1]
                            WavePeriodList[counter] = WavePeriod[i2]
                            UpliftList[counter]     = Uplift[i3]
                            DList[counter]          = D[i4]
                            BcList[counter]         = Bc[i5]
                            ModNameList[counter]    = 'SCAPE'
                            RunList[counter]        = counter+1
                            counter = counter+1
        # create the parameter dataframe
        df_paramRuns = pd.DataFrame({'Run':RunList,               'ModelName':ModNameList,
                                     'WaveHeight':WaveHeightList, 'WavePeriod':WavePeriodList,
                                     'Uplift':UpliftList,         'D':DList,
                                     'Bc':BcList})
                                    
    elif paramMod.name=='Buzz':
        for i1 in np.arange(nWaveHeight):
            for i2 in np.arange(nWavePeriod):
                for i3 in np.arange(nUplift):
                    for i4 in np.arange(nD):
                        for i5 in np.arange(nBc):
                            WaveHeightList[counter] = WaveHeight[i1]
                            WavePeriodList[counter] = WavePeriod[i2]
                            UpliftList[counter]     = Uplift[i3]
                            DList[counter]          = D[i4]
                            BcList[counter]         = Bc[i5]
                            ModNameList[counter]    = 'Buzz'
                            RunList[counter]        = counter+1
                            counter = counter+1
        # create the parameter dataframe
        df_paramRuns = pd.DataFrame({'Run':RunList,               'ModelName':ModNameList,
                                     'WaveHeight':WaveHeightList, 'WavePeriod':WavePeriodList,
                                     'Uplift':UpliftList,         'D':DList,
                                     'Bc':BcList})
        
    return df_paramRuns
        
# make arrays in param definition