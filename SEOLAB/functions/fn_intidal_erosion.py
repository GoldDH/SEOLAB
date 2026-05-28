def fn_intidal_erosion(tide_H, E_max, z=[(-999)], param=[(-999)]):
    """ 
    Erosion law based on calibrated lognormal distribution.
    If lognormal parameters are not provided, a default distribution will be issued.
    If no elevation is queried, the shape of the function only will be issued.

    Input:
    tide_H: tidal range , m
    E_max: maximum rate of erosion to scale the erosion law, mm/yr
    optional:
    z: elevation above mean sea level, m, can be single value or array
    param: calibrated parameters of the lognormal distribution
    
    Return:
    E: erosion rate at the queried elevation(s) or erosion across the whole intertidal domain (same as E_ref)
    E_ref: reference erosion across the intertidal domain
    z_ref: intertidal elevation domain sampled

    """
    import numpy as np

    dz = 0.01   # step in elevation sampling, m

    # generate elevation samples covering 110% of intertidal domain
    z_min = -1.1*tide_H
    z_max =  1.1*tide_H
    z_ref = np.arange(z_min, z_max, dz)

    if param[0]==-999:
        # generate a default lognormal distribution fitting the intertidal domain
        mu=1.55
        sigma=0.7

        # Map x linearly to (0, 1], then to a canonical lognormal domain
        z_norm = (z_ref - z_min) / (z_max - z_min)          # [0, 1]
        z_norm = 1 - z_norm
        z_log  = z_norm * (np.exp(4 * sigma) - 1e-9) + 1e-9  # (0, exp(4σ)]
        
        # lognormal pdf
        E_ref = (1 / (z_log * sigma * np.sqrt(2 * np.pi))) * np.exp(-((np.log(z_log) - mu) ** 2) / (2 * sigma ** 2))
        E_ref = E_max * E_ref/E_ref.max()  # Scale to reference max erosion value

        # if there is no queried elevation, return an array of elevation and rates
        if np.sum(z)==-999:
            E = E_ref

        # if elevation is queried, interpolate from the curve
        else:
            z = np.asarray(z).ravel()
            E = np.interp(z, z_ref, E_ref)      # ← interp handles arrays natively
        
            # Zero out values outside the domain
            out_of_bounds = (z < np.min(z_ref)) | (z > np.max(z_ref))
            E[out_of_bounds] = 0.0

    else:
        mu = param[0]
        sigma = param[1]
        shift = param[2]

        # first calculate the full range of weathering across the intertidal zone 
        z_shifted = z_ref-shift   # shift z-coordinates (so they are all <0)

        # lognormal pdf
        E_ref = 1 / (-z_shifted * sigma * np.sqrt(2 * np.pi)) * np.exp(-((np.log(-z_shifted) - mu)**2) / (2 * sigma**2))
        E_ref = E_max * E_ref/np.max(E_ref)  # scale reference erosion curve

        # if there is no queried elevation, return an array of elevation and rates
        if np.sum(z)==-999:
            E = E_ref

        # if elevation is queried, interpolate from the curve
        else:
            if z<np.min(z_ref) or z>np.max(z_ref):
                E = 0    # set weathering rate to zero if it's outside of 110% of the intertidal domain
            else:
                E = np.interp(z,z_ref,E_ref)  # interpolate point value from reference curve


    return E
    # return E, E_ref, z_ref