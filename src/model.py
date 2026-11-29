"""Continuous fitness-fatigue model: Yang and Lin (2025), Eqs. (5), (6), (8)."""

import numpy as np


def athlete_parameters(athlete_id):
    """Return a fresh published parameter dictionary; time constants are days."""
    sets = {
        'athlete_1': {'tau1': 25.0, 'tau2': 10.0, 'k1': 1.0, 'k2': 2.0},
        'athlete_2': {'tau1': 30.0, 'tau2': 5.0, 'k1': 1.0, 'k2': 2.0},
    }
    if athlete_id not in sets:
        raise ValueError('athlete_id must be athlete_1 or athlete_2')
    return sets[athlete_id].copy()


def _scalars(values, keys, label, positive=False):
    if not isinstance(values, dict) or set(values) != set(keys):
        raise ValueError(f'{label} must contain exactly {keys}')
    result = {}
    for key in keys:
        value = np.asarray(values[key])
        if value.ndim != 0 or value.dtype.kind not in 'iuf' or not np.isfinite(value):
            raise ValueError(f'{label}.{key} must be a finite real scalar')
        result[key] = float(value)
        if positive and result[key] <= 0:
            raise ValueError(f'{label}.{key} must be positive')
    return result


def _vector(values, name):
    array = np.asarray(values)
    if array.ndim != 1 or array.dtype.kind not in 'iuf' or not np.all(np.isfinite(array)):
        raise ValueError(f'{name} must be a finite real one-dimensional array')
    return array.astype(float, copy=True)


def simulate(time, training_load, parameters, initial_state, numerical_settings):
    """Propagate exact states on a nodal day grid with explicit load semantics.

    Settings: method='exact', control='left'/'right'/'linear', time_unit='day',
    load_unit='percent', state_unit='arbitrary'. See docs/INTEGRATION.md.
    For nonzero initial states performance_offset is an additive intercept,
    not necessarily the initial performance. No optimization or I/O occurs.
    """
    required = {'method', 'control', 'time_unit', 'load_unit', 'state_unit'}
    if not isinstance(numerical_settings, dict) or set(numerical_settings) != required:
        raise ValueError(f'numerical_settings must contain exactly {sorted(required)}')
    for key, expected in [('method', 'exact'), ('time_unit', 'day'),
                          ('load_unit', 'percent'), ('state_unit', 'arbitrary')]:
        if numerical_settings[key] != expected:
            raise ValueError(f'{key} must be {expected}')
    control = numerical_settings['control']
    if control not in ('left', 'right', 'linear'):
        raise ValueError('control must be left, right or linear')
    t = _vector(time, 'time')
    load = _vector(training_load, 'training_load')
    if len(t) < 2 or load.shape != t.shape:
        raise ValueError('time and training_load need equal lengths of at least two')
    with np.errstate(over='ignore'):
        intervals = np.diff(t)
    if np.any(intervals <= 0) or not np.all(np.isfinite(intervals)):
        raise ValueError('time must be strictly increasing with finite intervals')
    if np.any((load < 0) | (load > 100)):
        raise ValueError('training_load must be between 0 and 100 percent')
    pars = _scalars(parameters, ('tau1', 'tau2', 'k1', 'k2'), 'parameters', True)
    state = _scalars(initial_state, ('fitness', 'fatigue', 'performance_offset'), 'initial_state')
    output = {'time': t, 'training_load': load}
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        try:
            for name, tau_name, gain_name in [('fitness', 'tau1', 'k1'), ('fatigue', 'tau2', 'k2')]:
                tau, gain = pars[tau_name], pars[gain_name]
                x = np.empty_like(t)
                x[0] = state[name]
                for i, h in enumerate(intervals):
                    z = h / tau
                    decay = np.exp(-z)
                    # Stable exact convolution weights, including very small intervals.
                    if z < 1e-5:
                        phi1 = 1-z/2+z*z/6-z**3/24+z**4/120
                        phi2 = .5-z/6+z*z/24-z**3/120+z**4/720
                    else:
                        phi1 = -np.expm1(-z)/z
                        phi2 = (1-phi1)/z
                    q = load[i+1] if control == 'right' else load[i]
                    forcing = h*phi1*q
                    if control == 'linear':
                        forcing += h*phi2*(load[i+1]-load[i])
                    x[i+1] = decay*x[i] + gain*forcing
                output[name] = x
            output['performance'] = state['performance_offset'] + output['fitness'] - output['fatigue']
        except FloatingPointError as exc:
            raise ValueError('inputs exceed the finite numerical range') from exc
    if not all(np.all(np.isfinite(output[key])) for key in ('fitness','fatigue','performance')):
        raise ValueError('simulation produced non-finite states')
    output['metadata'] = {'parameters': pars, 'initial_state': state,
                          'numerical_settings': numerical_settings.copy(),
                          'internal_grid': 'output intervals; exact propagation; no adaptive steps'}
    return output
