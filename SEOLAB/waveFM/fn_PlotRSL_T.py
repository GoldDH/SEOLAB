# imports and aliases
import numpy as np                      # import numpy and create alias
import math
import seaborn as sns
import matplotlib as plt
from   cmcrameri import cm

def fn_PlotRSL_T(fig,ax,df_T,Time,RSL,Name,TimeStamp):
    
    '''
    Visualization function
    Plots a Relative Sea Level curve with age and elevation of categorical terraces
    
    df_T          dataframe with terrace information
    Time          time coordinates
    RSL           relative sea level
    TimeStamp     time stamp of the model run
    '''

    # plt.style.use('classic')
    
    Label = Name+"\n"+TimeStamp
    
    sns.scatterplot(x='T_meanAge', y='T_meanZ',size='Width',sizes=(40, 300),data=df_T,color='yellowgreen',ax=ax)

    for i in np.arange(len(df_T.index)):
        ax.plot([df_T['T_minAge'][i], df_T['T_maxAge'][i]], [df_T['T_meanZ'][i],df_T['T_meanZ'][i]], color='darkolivegreen')
        ax.plot([df_T['T_meanAge'][i],df_T['T_meanAge'][i]],[df_T['T_minZ'][i], df_T['T_maxZ'][i]], color='darkolivegreen')

    ax.plot(Time,RSL,linewidth=1.5,color='royalblue')
    ax.text(Time.max()-0.1*(Time.max()-Time.min()), (RSL.min()-20)+0.1*(RSL.max()-RSL.min()+40), Label, ha='right', fontsize='x-small')
    ax.grid(axis='y')
    ax.set_ylim(RSL.min()-20,RSL.max()+20)
    ax.set_xlabel('time, ka')
    ax.set_ylabel('elevation, m')
    ax.set_title('Distribution of terraces along RSL')
    fig.tight_layout()
    