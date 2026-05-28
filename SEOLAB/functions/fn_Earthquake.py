import numpy as np
import xarray as xr

def generate_gr_magnitudes(n_events, b_value=1.0, min_mag=2.0, max_mag=8.0):
    """
    Generate earthquake magnitudes following the Gutenberg-Richter distribution.
    
    Parameters:
    -----------
    n_events : int
        Number of earthquakes to generate
    b_value : float
        The b-value in the G-R relation (typically ~1.0)
    min_mag : float
        Minimum magnitude (completeness threshold)
    max_mag : float
        Maximum magnitude (physical upper limit)
    
    Returns:
    --------
    magnitudes : array
        Array of earthquake magnitudes
    """
    # Generate uniform random numbers
    u = np.random.uniform(0, 1, n_events)
    
    # Transform to G-R distribution using inverse transform sampling
    beta = b_value * np.log(10)  # Convert b-value to beta
    
    # Truncated exponential distribution
    magnitudes = min_mag - (1/beta) * np.log(1 - u * (1 - np.exp(-beta * (max_mag - min_mag))))
    
    return magnitudes

def generate_earthquake_times(n_events, time_span_years, temporal_model='poisson'):
    """
    Generate earthquake occurrence times.
    
    Parameters:
    -----------
    n_events : int
        Number of earthquakes
    time_span_years : float
        Total time span in years
    temporal_model : str
        'poisson' for random (Poisson process) or 'uniform' for evenly spaced
    
    Returns:
    --------
    times : array
        Earthquake occurrence times in years
    """
    if temporal_model == 'poisson':
        # Generate inter-event times from exponential distribution
        mean_rate = n_events / time_span_years
        inter_event_times = np.random.exponential(1/mean_rate, n_events)
        times = np.cumsum(inter_event_times)
        # Rescale to fit within time span
        times = times * (time_span_years / times[-1])
    elif temporal_model == 'uniform':
        times = np.sort(np.random.uniform(0, time_span_years, n_events))
    else:
        raise ValueError("temporal_model must be 'poisson' or 'uniform'")
    
    return times

def toSimlabU(time_array,
              magnitudes    = None,
              times         = None,
              n_earthquakes = 5000,
              b_value       = 1.0,
              min_magnitude = 2.0,
              max_magnitude = 7.5,
              slip2throw    = 0.2,
              seed          = None,
              temporal_model = 'poisson'):
    """
    Convert earthquakes into vertical displacement in xsimlab input format.
    If magnitudes and times are not provided, generates them automatically.

    Parameters
    ----------
    time_array     : numpy array — temporal bin used in the model
    magnitudes     : array, optional — if None, generated from G-R distribution
    times          : array, optional — if None, generated from temporal model
    n_earthquakes  : int   — used only if magnitudes/times are None
    b_value        : float — used only if magnitudes is None
    min_magnitude  : float — used only if magnitudes is None
    max_magnitude  : float — used only if magnitudes is None
    slip2throw     : float — conversion ratio of slip to throw
    seed           : int   — random seed (used only if generating events)
    temporal_model : str   — 'poisson' or 'uniform' (used only if times is None)

    Returns
    -------
    U          : xr.DataArray  uplift rate (mm/yr) on time_array coords
    times      : np.ndarray    earthquake occurrence times (yr)
    magnitudes : np.ndarray    earthquake magnitudes
    """
    if seed is not None:
        np.random.seed(seed)

    time_span = float(time_array[-1] - time_array[0])

    # --- generate if not provided ---
    if magnitudes is None:
        magnitudes = generate_gr_magnitudes(n_earthquakes, b_value,
                                            min_magnitude, max_magnitude)
    if times is None:
        times = generate_earthquake_times(n_earthquakes, time_span,
                                          temporal_model=temporal_model)

    # --- convert to uplift ---
    displacement = 10**((magnitudes - 6.69) / 0.74)
    throw        = displacement * slip2throw
    timestep     = np.diff(time_array)[0]

    bin_edges = np.concatenate([
        [time_array[0]  - (time_array[1] - time_array[0])  / 2],
        (time_array[:-1] + time_array[1:]) / 2,
        [time_array[-1] + (time_array[-1] - time_array[-2]) / 2]
    ])

    U_binned, _ = np.histogram(times, bins=bin_edges, weights=throw)
    U_mmyr      = (U_binned * 1000) / timestep   # m/step → mm/yr
    U           = xr.DataArray(U_mmyr, coords={'time': time_array}, dims=['time'])

    return U, times, magnitudes