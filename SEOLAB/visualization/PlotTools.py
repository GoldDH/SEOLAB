import numpy as np
import xarray as xr
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy.ndimage import uniform_filter1d

# ─────────────────────────────────────────────────────────────────────────────
# Layer 0 — Pure algorithms (no xarray / ds dependency)
# ─────────────────────────────────────────────────────────────────────────────

def find_terrace(x, elev, W_thres, H_thres, slope_thres, win=11):
    """
    Detect terrace segments in an elevation profile.

    Parameters
    ----------
    x           : 1-D array of positions
    elev        : 1-D array of elevations
    W_thres     : minimum terrace width (same units as x)
    H_thres     : maximum vertical gap for merging neighbouring segments
    slope_thres : maximum slope (degrees) to be considered flat
    win         : smoothing window size (odd integer)

    Returns
    -------
    list of index arrays, one per detected terrace (empty array if none found)
    """
    k   = np.ones(win, float) / win
    z_s = np.convolve(elev, k, mode='same')
    slope = np.degrees(np.arctan(np.abs(np.gradient(z_s, x))))

    flat_idx = np.flatnonzero(np.abs(slope) <= slope_thres)
    if flat_idx.size == 0:
        return np.empty(0, dtype=int)

    breaks = (np.diff(flat_idx) - 1) != 0
    cuts   = np.flatnonzero(breaks) + 1
    runs   = np.split(flat_idx, cuts)

    # filter: minimum 3 points AND minimum width
    kept = [run for run in runs
            if run.size >= 3 and (x[run[-1]] - x[run[0]]) >= W_thres]

    if not kept:
        return np.empty(0, dtype=int)

    # merge neighbouring segments if vertical jump <= H_thres
    terraces = []
    cur = kept[0]
    for nxt in kept[1:]:
        if abs(elev[cur[-1]] - elev[nxt[0]]) <= H_thres:
            cur = np.concatenate((cur, nxt))
        else:
            terraces.append(cur)
            cur = nxt
    terraces.append(cur)

    return terraces if terraces else np.empty(0, dtype=int)

def find_shoreline(ds,i):
    elev = ds.topo__elevation.isel(otime = i)
    t = ds.otime.isel(otime = i)
    sl = ds.sea_level__sea_level.sel(time = t)
    sh_e = ds.sea_level__wave_planation_depth

    # Find where elevation crosses sl + sh_e (shoreface base)
    sh_diff = (elev - sl + sh_e).values
    sh = np.argmin(np.abs(sh_diff))  # closest to zero
    return sh

# ─────────────────────────────────────────────────────────────────────────────
# Layer 1 — ds helpers  (computation only, no plotting)
# ─────────────────────────────────────────────────────────────────────────────

def get_corrected_elevation(ds, i):
    """
    Return uplift-corrected elevation as a numpy array for otime index i.
    Handles both scalar U (mm/yr) and time-varying U (mm/yr with time dim).
    """
    z = ds.topo__elevation.isel(otime=i).values
    u = ds.uplift__U
    t = ds.otime.isel(otime=i)

    if 'time' in u.dims:
        timestep = float(ds.time.diff('time')[0])
        cum_u = (u.cumsum(dim='time')
                  .shift(time=1, fill_value=0)
                  .sel(time=t, method='nearest'))
        return z - float(cum_u) * 0.001 * timestep
    else:
        return z - float(u) * float(t) * 0.001
    
def get_relative_sea_level(ds):
    """
    Compute relative sea level (RSL) corrected for uplift, referenced to
    the last timestep (RSL[-1] = 0).
 
    RSL = sea_level - cumulative_uplift - RSL_final
 
    Handles both scalar U (mm/yr) and time-varying U (mm/yr with time dim).
 
    Parameters
    ----------
    ds : xarray Dataset  (xsimlab output, must contain
                          sea_level__sea_level and uplift__U)
 
    Returns
    -------
    RSL     : xr.DataArray  RSL on 'time' coordinate (m), referenced to last step
    RSL_ref : float         absolute RSL value at last timestep (m), useful for
                            converting back to absolute elevations
    """

    sl = ds['sea_level__sea_level']
    u  = ds['uplift__U']
    t  = ds['time']
 
    if 'time' in u.dims:
        timestep  = float(t.diff('time')[0])
        cum_uplift = (u.cumsum(dim='time')
                       .shift(time=1, fill_value=0)) * 0.001 * timestep
    else:
        cum_uplift = float(u) * 0.001 * t   # scalar U: cumulative = U * t
 
    RSL     = sl - cum_uplift
    RSL_ref = float(RSL.isel(time=-1))
    RSL     = RSL - RSL_ref                 # reference to last timestep = 0
 
    return RSL, RSL_ref

def erosion_quantity_tracking(ds):
    """
    Compute per-otime erosion quantities.

    Returns
    -------
    delta_tot      : xr.DataArray
    sum_delta_tot  : xr.DataArray  total elevation change per otime (m x-units)
    sum_delta_salt : xr.DataArray  salt-weathering contribution per otime
    ratio          : xr.DataArray  salt fraction (%)
    sizes_all      : np.ndarray    marker sizes for scatter plots
    """
    u   = ds['uplift__U']
    ot  = ds['otime']
    elev = ds['topo__elevation']   # shape: (otime, x)

    # --- elevation change between otime snapshots ---
    delta_elev = elev.diff(dim='otime')   # shape: (otime-1, x)

    # --- cumulative uplift at each otime ---
    # get_relative_sea_level already handles scalar vs time-varying U
    # but here we just need uplift between otime steps
    if 'time' in u.dims:
        timestep  = float(ds['time'].diff('time')[0])
        cum_uplift = (u.cumsum(dim='time')
                       .shift(time=1, fill_value=0)
                       * 0.001 * timestep)
        # sample cumulative uplift at each otime
        cum_uplift_ot = cum_uplift.sel(time=ot, method='nearest')
        # uplift between otime steps
        delta_uplift = cum_uplift_ot.diff(dim='otime')
    else:
        # scalar U: uplift per otime interval = U * 0.001 * dt_otime
        dt_otime     = ot.diff('otime')                 # duration of each interval
        delta_uplift = float(u) * 0.001 * dt_otime      # shape: (otime-1,)

    # --- total elevation change minus uplift ---
    delta_tot  = delta_elev - delta_uplift               # shape: (otime-1, x)

    # --- salt weathering: sum delta_elevation over each otime interval ---
    # delta_salt is on 'time', bin it to otime
    delta_salt_time = ds['erosion_mode2__delta_elevation'].sum(dim='x', skipna=True)

    ts  = ds['time'].values
    ots = ot.values
    pos  = np.searchsorted(ots, ts, side='right')
    mask = pos > 0
    bins = pos[mask] - 1
    nb   = len(ots)
    salt_by = np.bincount(bins, weights=delta_salt_time.values[mask], minlength=nb)

    # --- sum delta_tot over x ---
    sum_delta_tot  = delta_tot.sum(dim='x', skipna=True)  # shape: (otime-1,)

    # align salt to otime-1 (drop first otime since diff removes it)
    # salt_by[0] corresponds to otime[0], but delta_tot starts at otime[1]
    salt_by_diff   = salt_by[:-1]    # drop first bin to match diff alignment
    sum_delta_salt = xr.DataArray(salt_by_diff, dims='otime',
                                  coords={'otime': ot.isel(otime=slice(1, None))})
    sum_delta_tot  = sum_delta_tot.assign_coords(
                        otime=ot.isel(otime=slice(1, None)))

    # --- ratio ---
    tot_vals  = sum_delta_tot.values
    salt_vals = sum_delta_salt.values
    ratio_by  = np.full(len(tot_vals), np.nan, dtype=float)
    nz        = tot_vals != 0
    ratio_by[nz] = 100 * (salt_vals[nz] / tot_vals[nz])
    ratio = xr.DataArray(ratio_by, dims='otime',
                         coords={'otime': ot.isel(otime=slice(1, None))})

    # --- marker sizes ---
    mag    = np.abs(tot_vals)
    lo, hi = np.nanpercentile(mag, [5, 95])
    if not np.isfinite(lo) or not np.isfinite(hi) or hi <= lo:
        lo, hi = np.nanmin(mag), np.nanmax(mag)
        if hi <= lo:
            lo, hi = 0.0, 1.0

    s_min, s_max = 5.0, 40.0
    sizes_all = s_min + (np.clip(mag, lo, hi) - lo) / (hi - lo + 1e-12) * (s_max - s_min)

    return delta_tot, sum_delta_tot, sum_delta_salt, ratio, sizes_all


def sea_level_change_rate(RSL, otime):
    """
    Compute the rate of RSL change differentiated along otime.

    Parameters
    ----------
    RSL   : DataArray with 'time' coordinate
    otime : Dataset or DataArray with 'otime' coordinate

    Returns
    -------
    dRSL_dt : DataArray on 'otime'
    """

    RSL_ot  = RSL.sel(time=otime['otime'])
    dRSL_dt = RSL_ot.differentiate('otime') * 1000 # change it to mm/yr

    return dRSL_dt

def track_terraces(ds, x, RSL_ref, W_thres, H_thres, slope_thres, win=11):
    """
    Track terrace segments across all otime steps.

    Parameters
    ----------
    ds          : xsimlab output dataset
    x           : 1-D array of positions
    RSL_ref     : reference RSL value to subtract from elevation
    W_thres     : minimum terrace width
    H_thres     : maximum vertical gap for merging
    slope_thres : maximum slope (degrees) to be considered flat
    win         : smoothing window size for find_terrace

    Returns
    -------
    df : pd.DataFrame with columns ['time_kyr', 'elevation', 'width']
         one row per detected terrace per timestep
    """
    otime = ds['otime']

    terr_time_all  = []
    terr_elev_all  = []
    terr_width_all = []

    for i in range(1, len(otime)):
        z_rel = get_corrected_elevation(ds, i) - RSL_ref

        terrace_chunks = find_terrace(x, z_rel, W_thres, H_thres,
                                      slope_thres, win=win)
        if len(terrace_chunks) > 0:
            t      = float(otime.isel(otime=i).values)
            means  = np.array([z_rel[r].mean() for r in terrace_chunks], dtype=float)
            widths = np.array([x[r[-1]] - x[r[0]] for r in terrace_chunks], dtype=float)

            terr_time_all.append(np.full(means.shape, t / 1000))
            terr_elev_all.append(means)
            terr_width_all.append(widths)

    if len(terr_time_all) == 0:
        return pd.DataFrame(columns=['time_kyr', 'elevation', 'width'])

    return pd.DataFrame({
        'time_kyr':  np.concatenate(terr_time_all),
        'elevation': np.concatenate(terr_elev_all),
        'width':     np.concatenate(terr_width_all),
    })

# ─────────────────────────────────────────────────────────────────────────────
# Layer 2 — Pure plot primitives  (plain numpy x, z — no ds)
# ─────────────────────────────────────────────────────────────────────────────

def plot_profile(ax, x, z, **kwargs):
    """Plot a single elevation profile."""
    ax.plot(x, z, **kwargs)


def plot_slope_barcode(ax_plot, ax_bar, x, z, *,
                       smooth_win=11,
                       slope_units="deg",
                       slope_vmax=5.0,
                       cmap_base="blue",
                       alpha=0.55,
                       bin_dz=1.0,
                       profile_color="black",
                       profile_lw=1.5):
    """
    Plot elevation profile + slope barcode.
    Accepts plain numpy x, z — no ds dependency.
    """
    # --- slope ---
    dzdx = np.gradient(z, x)
    if smooth_win and smooth_win > 1:
        dzdx = uniform_filter1d(dzdx, smooth_win)
    slope = np.degrees(np.arctan(dzdx)) if slope_units == "deg" else dzdx
    slope = np.abs(slope)

    # --- elevation bins ---
    zmin  = np.floor(z.min())
    zmax  = np.ceil(z.max())
    zbins = np.arange(zmin, zmax + bin_dz, bin_dz)
    zmid  = 0.5 * (zbins[:-1] + zbins[1:])

    slope_bin = np.full_like(zmid, np.nan, dtype=float)
    for k in range(len(zbins) - 1):
        mask = (z >= zbins[k]) & (z < zbins[k + 1])
        if np.any(mask):
            slope_bin[k] = np.nanmean(slope[mask])

    barcode = np.where(np.isnan(slope_bin), slope_vmax, slope_bin)[:, None]

    # # --- profile ---
    plot_profile(ax_plot, x, z, color=profile_color, lw=profile_lw)

    # --- barcode ---
    ax_bar.sharey(ax_plot)
    cmap = make_slope_cmap(cmap_base)
    im   = ax_bar.imshow(
        barcode,
        origin="lower", aspect="auto",
        extent=[0, 1, zmin, zmax],
        cmap=cmap, vmin=0, vmax=slope_vmax, alpha=alpha
    )
    ax_bar.set_xticks([])
    ax_bar.set_xlabel("Slope")
    cbar = ax_bar.get_figure().colorbar(im, ax=ax_bar, fraction=0.8)
    cbar.set_label(f"Slope ({slope_units})")


# ─────────────────────────────────────────────────────────────────────────────
# Layer 3 — ds dispatchers  (wire ds -> corrected arrays -> plot primitives)
# ─────────────────────────────────────────────────────────────────────────────

def plot_corrected_result(ds, ax, color, i):
    """Plot uplift-corrected profile from an xsimlab output dataset."""
    x = ds.x.values
    z = get_corrected_elevation(ds, i)
    plot_profile(ax, x, z, color=color)


def slope_barcode_1m(ds, i, ax_plot, ax_bar, **kwargs):
    """Plot uplift-corrected profile + slope barcode from an xsimlab output dataset."""
    x = ds.x.values
    z = get_corrected_elevation(ds, i)
    plot_slope_barcode(ax_plot, ax_bar, x, z, **kwargs)


# ─────────────────────────────────────────────────────────────────────────────
# Utilities
# ─────────────────────────────────────────────────────────────────────────────

def colors_by_values(base_color, values, max_lighten=0.65):
    """
    Return (N, 3) RGB array scaled by values.
    Min value -> darkest base color, max value -> most lightened toward white.
    """
    values = np.asarray(values, dtype=float)
    max_v, min_v = values.max(), values.min()
    frac   = np.zeros_like(values) if max_v == min_v else (values - min_v) / (max_v - min_v)
    amount = frac * max_lighten
    r, g, b = mcolors.to_rgb(base_color)
    return np.stack([
        r + (1 - r) * amount,
        g + (1 - g) * amount,
        b + (1 - b) * amount,
    ], axis=1)


def make_slope_cmap(base_color):
    """Dark-to-light colormap derived from a single base color."""
    base = np.array(mcolors.to_rgb(base_color), dtype=float)
    # c0   = base * 0.1
    c0   = np.array([0, 0, 0]) # black
    # c1   = base * 0.85 + 0.15
    c1   = base
    return mcolors.LinearSegmentedColormap.from_list(
        f"{base_color}_slope", [c0, c1]
    )

def _pad(lo, hi, frac=0.05):
    span = hi - lo
    pad  = frac * (span if np.isfinite(span) and span > 0 else 1.0)
    return (lo - pad, hi + pad)
