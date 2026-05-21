# imports and aliases
import numpy as np                      # import numpy and create alias
import math
from   cmcrameri import cm
import matplotlib as plt

def fn_PlotTopoAge(fig,ax,SL,X,Z,Z_lims,Age_ribbon,iXcoast,Name,TimeStamp):
    
    '''
    Visualization function
    Plots a profile from modeled topography showing age of last occupation
    
    SL            current sea level
    X             horizontal coordinates
    Z             topography
    Z_lims        extents of the vertical array to track occupation
    Age_ribbon    ribbon showing age of last occupation and hugging the topography
    iXcoast       index of coastline
    TimeStamp     time stamp of the model run
    '''
    
    # plt.style.use('classic')
    
    X = X/1000  # transform x coordinates in km
    
    Label = Name+"\n"+TimeStamp

    ax.fill_between((X[0], X[iXcoast]), (SL,SL), (Z_lims[0],Z_lims[0]), color='aliceblue', zorder=0)
    ax.fill_between(X, Z, X*0+Z_lims[0], color='gainsboro', zorder=1)

    target = ax.imshow(Age_ribbon,origin='lower', interpolation='bilinear', cmap=cm.batlow_r, extent=[X.min(), X.max(), Z_lims[0], Z_lims[1]],aspect='auto',zorder=2)

    clb = fig.colorbar(target, ax=ax, shrink = 0.5)
    clb.set_label('age, ka')

    ax.plot(X,Z,'saddlebrown',linewidth=2,zorder=4)
    ax.plot((X[0], X[iXcoast]), (SL,SL),'royalblue',linewidth=2,zorder=3)
    ax.text(X.max()-0.1*(X.max()-X.min()), Z_lims[0]+0.1*(Z_lims[1]-Z_lims[0]), Label, ha='right', fontsize='x-small')
    ax.grid(axis='y')
    ax.set_xlabel('distance, km')
    ax.set_ylabel('elevation, m')
    ax.set_ylim(Z_lims[0],Z_lims[1])
    ax.set_xlim(X.min(),X.max())
    ax.set_title('final topography & age of last occupation')