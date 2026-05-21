# imports and aliases
import numpy as np                      # import numpy and create alias
import math
import seaborn as sns
import matplotlib.pyplot as plt
from   cmcrameri import cm

def fn_PlotT5e_multiparam(df,Age_5e=120):
    
    '''
    Visualization function
    
    df   dataframe with parameters of each simulation and resulting presumed 5e geometry
    Age_5e   age of MIS 5e highstand
    '''
    
    df['Apparent/Real Uplift'] = df['ApparentUplift']/df['Uplift']
    
    # identify which parameters are changing, esp. uplift
    
    sns.set_theme()
    
    fig1, ax1 = plt.subplots()
    
    sns.scatterplot(x='WavePower', y='Uplift', s=3, color='black', alpha=0.2, data=df, ax=ax1)
    sns.scatterplot(x='WavePower', y='Uplift', size='T5eWidth', color='seagreen', data=df, ax=ax1)
    sns.move_legend(ax1, "upper left", bbox_to_anchor=(1, 1))
    ax1.set_title('distrib. of ~MIS5e terraces, %1.0f'%np.count_nonzero(~np.isnan(df['T5eWidth'])) + ' terraces out of %1.0f simul.'%len(df))
    plt.tight_layout()
    # fig1.savefig('simulation_output.pdf')
    
    
    fig2, ax2 = plt.subplots()
    sns.histplot(x='T5eWidth',y='T5eMeanZ',data=df,bins=14,pthresh=.01, cmap="mako_r", ax=ax2, cbar=True, cbar_kws=dict(shrink=.75))
    sns.scatterplot(x='T5eWidth',y='T5eMeanZ',data=df,alpha=0.3,s=10,color='black', ax=ax2)

    ax2.set_title('distrib. of ~MIS5e terraces, %1.0f' %np.count_nonzero(~np.isnan(df['T5eWidth']))
                 + ' terraces out of %1.0f simul.'%len(df))
    ax2.set_ylim(0,)
    # fig2.savefig('distrib5e.pdf')
    
    
    fig3, ((ax31, ax32), (ax33, ax34)) = plt.subplots(ncols=2,nrows=2,figsize=(8,6))
    sns.scatterplot(x='Uplift', y='T5eMeanZ',data=df, alpha=0.3, ax=ax31)
    sns.scatterplot(x='Uplift', y='T5eMeanAge',data=df, alpha=0.3, ax=ax32)
    ax33.plot()
    sns.scatterplot(x='Uplift', y='Apparent/Real Uplift',data=df, alpha=0.3, ax=ax33)
    sns.scatterplot(x='Uplift', y='T5eWidth',data=df, alpha=0.3, ax=ax34)
    plt.tight_layout()