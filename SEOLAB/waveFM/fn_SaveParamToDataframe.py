# imports and aliases
import numpy as np                      # import numpy and create alias
import pandas as pd
import math


def fn_SaveParamToDataframe(paramCom, paramMod, TimeStamp):
    
    '''
    Save model parameters into a dataframe
    
    paramCom   common parameters
    paramMod   model-specific parameters
    TimeStamp
    '''
    
    # save parameters in a a dataframe
    if paramMod.name == 'Anderson':
        df_Params = pd.DataFrame({'Name':['WaveHeight',             'WavePeriod',
                                          'Uplift',                 'D',
                                          'diffusion',              'maxTime',
                                          'dt',                     'sealevel',
                                          'ModelName',              'Bc',
                                          'Bi',                     'Kdis'],
                                  'Value':[paramCom.WaveHeight,      paramCom.WavePeriod,
                                           paramCom.Uplift,          paramCom.D,
                                           paramCom.diffusion,       paramCom.maxTime,
                                           paramCom.dt,              paramCom.sealevel,
                                           paramMod.name,            paramMod.Bc,
                                           paramMod.Bi,              paramMod.Kdis]})
    elif paramMod.name == 'SCAPE':
        df_Params = pd.DataFrame({'Name':['WaveHeight',             'WavePeriod',
                                          'Uplift',                 'D',
                                          'diffusion',              'maxTime',
                                          'dt',                     'sealevel',
                                          'ModelName',              'Bx'],
                                  'Value':[paramCom.WaveHeight,      paramCom.WavePeriod,
                                           paramCom.Uplift,          paramCom.D,
                                           paramCom.diffusion,       paramCom.maxTime,
                                           paramCom.dt,              paramCom.sealevel,
                                           paramMod.name,            paramMod.Bc]})
    elif paramMod.name == 'Buzz':
        df_Params = pd.DataFrame({'Name':['WaveHeight',             'WavePeriod',
                                          'Uplift',                 'D',
                                          'diffusion',              'maxTime',
                                          'dt',                     'sealevel',
                                          'ModelName',              'Bc'],
                                  'Value':[paramCom.WaveHeight,      paramCom.WavePeriod,
                                           paramCom.Uplift,          paramCom.D,
                                           paramCom.diffusion,       paramCom.maxTime,
                                           paramCom.dt,              paramCom.sealevel,
                                           paramMod.name,            paramMod.Bc]})
    # add timestamp    
    df_Params.timestamp = TimeStamp
        
        
    return df_Params