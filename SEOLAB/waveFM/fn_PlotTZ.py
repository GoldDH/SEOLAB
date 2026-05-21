# imports and aliases
import numpy as np                      # import numpy and create alias
import math
import pandas as pd
import seaborn as sns
import matplotlib as plt

def fn_PlotTZ(fig,ax,iT,T_id,iXcoast,SL,X,Z,Z_lims,Name,TimeStamp):
    
    '''
    Visualization function
    Plots categorical terraces on the modeled topography
    
    iT          index along X where slope is below a threshold
    T_id        categorical identification of successive terraces
    iXcoast     index of the position of the coastline
    SL          current sea level
    X           horizontal coordinates
    Z           topography
    Z_lims      vertical limits of the plots
    TimeStamp   timestamp of the model run
    '''
    # plt.style.use('classic')
    
    Label = Name+"\n"+TimeStamp
    
    X = X/1000  # transform x coordinates in km
    df = pd.DataFrame({'XT':X[iT], 'ZT':Z[iT], 'T_id':T_id})
    
    ax.fill_between((X[0], X[iXcoast]), (SL,SL), (Z_lims[0],Z_lims[0]), color='aliceblue', zorder=0)
    ax.fill_between(X, Z, X*0+Z_lims[0], color='gainsboro', zorder=1)
    ax.plot((X[0], X[iXcoast]), (SL,SL),'royalblue', linewidth=2, zorder=2)
    ax.plot(X,Z,'saddlebrown',linewidth=1, zorder=3)
    sns.scatterplot(x='XT', y='ZT', hue='T_id', data=df, palette="deep", linewidth=0, s=20, zorder=4)
    ax.text(X.max()-0.1*(X.max()-X.min()), Z_lims[0]+0.1*(Z_lims[1]-Z_lims[0]), Label, ha='right', fontsize='x-small')
    ax.set_ylim(Z_lims[0],Z_lims[1])
    ax.set_xlim(X.min(),X.max())
    ax.set_title('Categorical terraces')
    ax.grid(axis='y')
    ax.set_xlabel('distance, km')
    ax.set_ylabel('elevation, m')
    ax.get_legend().remove()