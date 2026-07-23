# SLcurve

## Overview

Choose which sea level scenario to simulate

## Input Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `mode` | `xs.variable` | `in` | Option : Static, Fluctuating, Fluctuating_A, Spratt, Bintanja, Clement |
| `current` | `xs.variable` | `in` | Final sea level elevation of the scenario. Which is current sea level at 0 ka |
| `supra_elev` | `xs.variable` | `in` | elevation of upper limit of intertidal zone relative to the sea level|
| `wave_planation_depth` | `xs.variable` | `in` | water depth of wave cut platform formation |

## Output Variables

| Variable | Type | Intent | Description |
|----------|------|--------|-------------|
| `sea_level` | `xs.variable` | `out` | Eustatic sea level at each timestep |

## Full code

```python
@xs.process
class SLcurve:
    """
    Choosing the sea level mode
    """
    mode = xs.variable(description = 'Option : Static, Fluctuating, Fluctuating_A, Spratt, Bintanja, Clement')
    current = xs.variable(description = 'Final sea level elevation of the scenario. Which is current sea level at 0 ka', attrs = {'units':'m'})
    supra_elev = xs.variable(default = 1.5, description = 'elevation of upper limit of intertidal zone relative to the sea level', attrs = {'units':'m'})
    wave_planation_depth = xs.variable(default = 0.2, description = 'water depth of wave cut platform formation', attrs = {'units':'m'})
    
    sea_level = xs.variable(intent = 'out', description ='Eustatic sea level at each timestep')
    
    def initialize(self):
        if self.mode == 'Spratt':
            self.df = pd.read_csv("./MOIM/SLcurves/SL_Spratt_Lisiecki_16.csv")
            # To ensure that this curve ends at sea_level__current
            self._spratt_offset = np.interp(0.0, self.df['Age, ka'], self.df['Elevation, m'])

        elif self.mode == 'Bintanja':
            fp = "./MOIM/SLcurves/41586_2008_BFnature07158_MOESM290_ESM.txt"
            with open(fp, "r") as f:
                for i, line in enumerate(f):
                    if line.strip().startswith("Time"):
                        header_line = i
                        break
            df = pd.read_csv(
                fp,
                sep=r"\s+",
                skiprows=header_line
            )
            t_kyr = df.iloc[:, 0].to_numpy(dtype=float)   # Time (kyr BP)
            sl_m  = df.iloc[:, 8].to_numpy(dtype=float)   # Global sea level relative to present (m)

            order = np.argsort(t_kyr)
            self._bint_t_kyr = t_kyr[order]
            self._bint_sl_m  = - sl_m[order]

            # To ensure that this curve ends at sea_level__current
            self._bint_offset = np.interp(0.0, self._bint_t_kyr, self._bint_sl_m)

        elif self.mode == 'Clement':
            self._cle_t_kyr = np.array([0, 4, 8, 9])
            self._cle_sl_m  = np.array([0, 2, 0, -7])
            
            # interpolate onto fine grid first
            t_fine  = np.linspace(0, 9, 1000)
            sl_fine = np.interp(t_fine, self._cle_t_kyr, self._cle_sl_m)
            
            # smooth with moving average window
            win = 100   # ← adjust this: larger = smoother
            sl_smooth = uniform_filter1d(sl_fine, win, mode = 'nearest')
            
            # store for use in run_step
            self._cle_t_fine  = t_fine
            self._cle_sl_fine = sl_smooth
 
    @xs.runtime(args = ['step_delta','step_start','sim_end'])
    def run_step(self, dt, t_start, t_sim_end):

        if self.mode == 'Static':
            self.sea_level = float(self.current)

        elif self.mode == 'Fluctuating':
            self.amplitude = 100 # m
            self.period = 100 # ky
            self.sea_level = float(self.amplitude / 2 * np.cos(t_start/(self.period * 1000) * 2 * np.pi)) - self.amplitude / 2 + self.current

        elif self.mode == 'Fluctuating_A':
            t = float(t_start)
            T = float(self.period)
            A = float(self.amplitude)
            r = float(self.asymmetry)   # 0-1, proportion of rising limb

            # phase within one cycle (0 to 1)
            phase = (t % T) / T

            if phase < r:
                # rising limb: 0 → 1 over proportion r
                sl = -A + 2 * A * (phase / r)
            else:
                # falling limb: 1 → 0 over proportion (1-r)
                sl = A - 2 * A * ((phase - r) / (1 - r))

            self.sea_level = float(sl + self.current)            

        elif self.mode == 'Spratt':
            age = (float(t_sim_end) - float(t_start)) / 1000.0
            self.sea_level = np.interp(age, self.df['Age, ka'], self.df['Elevation, m']) -self._spratt_offset + self.current

        elif self.mode == 'Bintanja':
            age = (float(t_sim_end) - float(t_start)) / 1000.0
            self.sea_level = np.interp(age, self._bint_t_kyr, self._bint_sl_m) - self._bint_offset + self.current

        elif self.mode == 'Clement':
            age = (float(t_sim_end) - float(t_start)) / 1000.0
            self.sea_level = float(np.interp(age, self._cle_t_fine, self._cle_sl_fine)) + self.current
```

## Notes

Any additional notes, caveats, or references.