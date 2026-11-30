"""Published no-OCT schedule and forward-backward sweep baseline."""

import numpy as np

from src.model import simulate


_OBJECTIVE_DEFINITION = 'terminal_fitness_minus_fatigue_minus_squared_load_integral'
_STATE_FIELDS = ('fitness', 'fatigue')


def _real_scalar(value, name):
    array = np.asarray(value)
    if array.ndim != 0 or array.dtype.kind not in 'iuf' or not np.isfinite(array):
        raise ValueError(f'{name} must be a finite real scalar')
    return float(array)


def _real_vector(value, name):
    array = np.asarray(value)
    if array.ndim != 1 or array.dtype.kind not in 'iuf' or not np.all(np.isfinite(array)):
        raise ValueError(f'{name} must be a finite real one-dimensional array')
    return array.astype(float, copy=True)


def traditional_training_load(time):
    """Return the paper's 128-day no-OCT schedule on the shared left-hold grid.

    The first 120 one-day intervals use load 100. The next eight intervals
    taper linearly from 91.25 to 30. The terminal node repeats the last
    effective interval load and has no state or objective-integral effect.
    """
    grid = _real_vector(time, 'time')
    if not np.array_equal(grid, np.arange(129, dtype=float)):
        raise ValueError('traditional_training_load requires the daily 0..128 grid')
    load = np.empty(129, dtype=float)
    load[:120] = 100.0
    load[120:128] = np.linspace(100.0, 30.0, 9)[1:]
    load[128] = load[127]
    return load


def _validate_problem(time, parameters, initial_state, objective, bounds,
                      numerical_settings, options):
    grid = _real_vector(time, 'time')
    if len(grid) < 2 or np.any(np.diff(grid) <= 0):
        raise ValueError('time must contain at least two strictly increasing values')
    if not isinstance(parameters, dict) or set(parameters) != {'tau1', 'tau2', 'k1', 'k2'}:
        raise ValueError('parameters must contain exactly tau1, tau2, k1 and k2')
    pars = {key: _real_scalar(value, f'parameters.{key}')
            for key, value in parameters.items()}
    if any(value <= 0 for value in pars.values()):
        raise ValueError('all model parameters must be positive')
    if not isinstance(objective, dict) or set(objective) != {'A', 'definition'}:
        raise ValueError('objective must contain exactly A and definition')
    penalty = _real_scalar(objective['A'], 'objective.A')
    if penalty <= 0 or objective['definition'] != _OBJECTIVE_DEFINITION:
        raise ValueError('objective requires A > 0 and the original objective definition')
    if not isinstance(bounds, dict) or set(bounds) != {'lower', 'upper'}:
        raise ValueError('bounds must contain exactly lower and upper')
    lower = _real_scalar(bounds['lower'], 'bounds.lower')
    upper = _real_scalar(bounds['upper'], 'bounds.upper')
    if lower < 0 or upper > 100 or lower > upper:
        raise ValueError('bounds must satisfy 0 <= lower <= upper <= 100 percent')
    required_settings = {'method', 'control', 'time_unit', 'load_unit', 'state_unit'}
    if not isinstance(numerical_settings, dict) or set(numerical_settings) != required_settings:
        raise ValueError(f'numerical_settings must contain exactly {sorted(required_settings)}')
    if numerical_settings.get('control') != 'left':
        raise ValueError('FBSM requires the shared left-held control convention')
    if not isinstance(options, dict) or set(options) != {
            'initial_control', 'relaxation', 'tolerance', 'max_iterations'}:
        raise ValueError(
            'options must contain exactly initial_control, relaxation, tolerance '
            'and max_iterations')
    relaxation = _real_scalar(options['relaxation'], 'options.relaxation')
    tolerance = _real_scalar(options['tolerance'], 'options.tolerance')
    max_iterations = options['max_iterations']
    if not 0 < relaxation <= 1:
        raise ValueError('options.relaxation must be in (0, 1]')
    if tolerance <= 0:
        raise ValueError('options.tolerance must be positive')
    if isinstance(max_iterations, (bool, np.bool_)) or not isinstance(
            max_iterations, (int, np.integer)) or max_iterations < 1:
        raise ValueError('options.max_iterations must be a positive integer')
    initial_control = np.asarray(options['initial_control'])
    if initial_control.ndim == 0:
        initial = np.full(len(grid) - 1,
                          _real_scalar(initial_control, 'options.initial_control'))
    else:
        initial = _real_vector(initial_control, 'options.initial_control')
        if initial.shape != (len(grid) - 1,):
            raise ValueError('options.initial_control must be scalar or have N-1 entries')
    if np.any((initial < lower) | (initial > upper)):
        raise ValueError('options.initial_control must satisfy the load bounds')
    # The shared simulator owns validation of initial states and the full settings schema.
    full_load = np.r_[initial, initial[-1]]
    simulate(grid, full_load, pars, initial_state, numerical_settings)
    return grid, pars, initial_state.copy(), penalty, lower, upper, {
        'method': numerical_settings['method'],
        'control': numerical_settings['control'],
        'time_unit': numerical_settings['time_unit'],
        'load_unit': numerical_settings['load_unit'],
        'state_unit': numerical_settings['state_unit'],
    }, relaxation, tolerance, int(max_iterations), initial


def _adjoints(intervals, parameters):
    decay_fitness = np.exp(-intervals / parameters['tau1'])
    decay_fatigue = np.exp(-intervals / parameters['tau2'])
    adjoint_fitness = np.empty(len(intervals) + 1, dtype=float)
    adjoint_fatigue = np.empty(len(intervals) + 1, dtype=float)
    adjoint_fitness[-1] = 1.0
    adjoint_fatigue[-1] = -1.0
    for index in range(len(intervals) - 1, -1, -1):
        adjoint_fitness[index] = decay_fitness[index] * adjoint_fitness[index + 1]
        adjoint_fatigue[index] = decay_fatigue[index] * adjoint_fatigue[index + 1]
    return decay_fitness, decay_fatigue, adjoint_fitness, adjoint_fatigue


def _run_forward(grid, control, parameters, initial_state, numerical_settings):
    trajectory = simulate(
        grid, np.r_[control, control[-1]], parameters, initial_state, numerical_settings)
    return trajectory


def _objective_value(trajectory, interval_load, intervals, penalty):
    with np.errstate(over='ignore', invalid='ignore'):
        squared_load_integral = float(np.dot(intervals, interval_load * interval_load))
        value = float(trajectory['fitness'][-1] - trajectory['fatigue'][-1]
                      - penalty * squared_load_integral)
    if not np.isfinite(value) or not np.isfinite(squared_load_integral):
        raise ValueError('objective calculation exceeded the finite numerical range')
    return value, squared_load_integral


def solve_fbsm(time, parameters, initial_state, objective, bounds,
               numerical_settings, options):
    """Solve the original bounded load problem by a discrete FBSM.

    Left-held interval controls are optimized against the exact shared model.
    The backward sweep is the discrete adjoint of that exact transition, and
    the update maximizes the matching interval objective. The explicit options
    have no hidden defaults. A nonconverged run returns its last full iterate
    with ``converged=False`` and an explicit failure status.
    """
    (grid, pars, state, penalty, lower, upper, settings, relaxation, tolerance,
     max_iterations, control) = _validate_problem(
        time, parameters, initial_state, objective, bounds, numerical_settings, options)
    intervals = np.diff(grid)
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        decay_fitness, decay_fatigue, _, _ = _adjoints(intervals, pars)
        response_fitness = (
            pars['k1'] * pars['tau1']
            * -np.expm1(-intervals / pars['tau1']))
        response_fatigue = (
            pars['k2'] * pars['tau2']
            * -np.expm1(-intervals / pars['tau2']))
    if not all(np.all(np.isfinite(values)) for values in
               (decay_fitness, decay_fatigue, response_fitness, response_fatigue)):
        raise ValueError('time intervals and parameters exceed the finite numerical range')

    previous_states = None
    previous_adjoints = None
    history = []
    converged = False
    final = None
    for iteration in range(1, max_iterations + 1):
        trajectory = _run_forward(grid, control, pars, state, settings)
        _, _, adjoint_fitness, adjoint_fatigue = _adjoints(intervals, pars)
        numerator = (response_fitness * adjoint_fitness[1:]
                     + response_fatigue * adjoint_fatigue[1:])
        with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
            unconstrained = numerator / (2.0 * penalty * intervals)
        if not np.all(np.isfinite(unconstrained)):
            raise ValueError('control update exceeded the finite numerical range')
        candidate = np.clip(unconstrained, lower, upper)
        fixed_point_residual = float(np.max(np.abs(candidate - control)))
        next_control = relaxation * candidate + (1.0 - relaxation) * control
        control_change = float(np.max(np.abs(next_control - control)))
        if previous_states is None:
            state_change = None
            adjoint_change = None
            convergence_residual = None
        else:
            state_change = max(
                float(np.max(np.abs(trajectory[name] - previous_states[name])))
                for name in _STATE_FIELDS)
            adjoint_change = max(
                float(np.max(np.abs(current - previous)))
                for current, previous in zip(
                    (adjoint_fitness, adjoint_fatigue), previous_adjoints))
            convergence_residual = max(
                fixed_point_residual, state_change, adjoint_change)
        history.append({
            'iteration': iteration,
            'control_change_pct': control_change,
            'fixed_point_residual_pct': fixed_point_residual,
            'state_change_au': state_change,
            'adjoint_change': adjoint_change,
            'max_absolute_change': convergence_residual,
        })
        final = (trajectory, adjoint_fitness, adjoint_fatigue, control.copy(),
                 fixed_point_residual, control_change, state_change, adjoint_change)
        if convergence_residual is not None and convergence_residual < tolerance:
            converged = True
            break
        previous_states = {name: trajectory[name].copy() for name in _STATE_FIELDS}
        previous_adjoints = (adjoint_fitness.copy(), adjoint_fatigue.copy())
        control = next_control

    (trajectory, adjoint_fitness, adjoint_fatigue, interval_load,
     fixed_residual, control_change, state_change, adjoint_change) = final
    full_load = np.r_[interval_load, interval_load[-1]]
    trajectory['training_load'] = full_load
    objective_value, squared_load_integral = _objective_value(
        trajectory, interval_load, intervals, penalty)
    constraint_violation = max(
        float(np.max(np.maximum(lower - interval_load, 0.0))),
        float(np.max(np.maximum(interval_load - upper, 0.0))))
    metadata = {
        'method': 'FBSM',
        'objective': {'A': penalty, 'definition': _OBJECTIVE_DEFINITION},
        'bounds': {'lower': lower, 'upper': upper, 'unit': 'percent'},
        'parameters': pars.copy(),
        'initial_state': state,
        'time_grid_days': grid.tolist(),
        'numerical_settings': settings,
        'solver_options': {
            'initial_control': np.asarray(options['initial_control']).tolist(),
            'relaxation': relaxation,
            'tolerance': tolerance,
            'max_iterations': max_iterations,
            'convergence_norm': 'maximum_absolute_change_all_variables',
        },
        'discretization': 'exact state propagation; left-held interval control',
    }
    return {
        'trajectory': trajectory,
        'objective_value': objective_value,
        'metrics': None,
        'converged': converged,
        'status': 'converged' if converged else 'maximum_iterations_reached',
        'iterations': iteration,
        'diagnostics': {
            'evaluation_status': 'not_evaluated',
            'trajectory_status': ('complete' if converged
                                  else 'complete_for_last_nonconverged_iterate'),
            'convergence_history': history,
            'max_fixed_point_residual_pct': fixed_residual,
            'max_control_change_pct': control_change,
            'max_state_change_au': state_change,
            'max_adjoint_change': adjoint_change,
            'max_constraint_violation_pct': constraint_violation,
            'adjoint_terminal_fitness': float(adjoint_fitness[-1]),
            'adjoint_terminal_fatigue': float(adjoint_fatigue[-1]),
            'adjoint_fitness': adjoint_fitness,
            'adjoint_fatigue': adjoint_fatigue,
            'squared_load_integral_pct2_day': squared_load_integral,
        },
        'metadata': metadata,
    }
