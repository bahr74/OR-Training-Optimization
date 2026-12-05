"""Small shared adapters for bonus experiments using the validated core APIs."""

from copy import deepcopy
from time import perf_counter
import numpy as np
from scipy.optimize import linprog, minimize, Bounds, LinearConstraint
from src.model import simulate, athlete_parameters
from src.improvement import build_discrete_problem, objective_value_and_gradient, solve_improved
from src.evaluation import summarize

SETTINGS = {'method': 'exact', 'control': 'left', 'time_unit': 'day',
            'load_unit': 'percent', 'state_unit': 'arbitrary'}
ZERO = {'fitness': 0., 'fatigue': 0., 'performance_offset': 0.}
OPTIONS = {'initial_control': 50., 'max_iterations': 1000, 'ftol': 1e-11,
           'load_tolerance': 1e-6, 'fatigue_tolerance': 1e-6}
TOLERANCE = 1e-6


def default_configuration(athlete='athlete_1', horizon=128):
    """Return explicit daily settings; thresholds are hypothetical, not clinical."""
    if isinstance(horizon, bool) or int(horizon) != horizon or horizon < 1:
        raise ValueError('horizon must be a positive integer number of days')
    parameters = athlete_parameters(athlete)
    constraints = {'max_fatigue': .8*parameters['k2']*parameters['tau2']*100,
                   'max_daily_load_change': 30.}
    days = list(range(7, int(horizon)+1, 7))
    if days:
        constraints.update(recovery_days=days, recovery_max_load=20.)
    return {'time': np.arange(int(horizon)+1, dtype=float),
            'parameters': parameters, 'initial_state': ZERO.copy(),
            'objective': {'A': .0003, 'definition':
                'terminal_fitness_minus_fatigue_minus_squared_load_integral'},
            'bounds': {'lower': 0., 'upper': 100.},
            'constraints': constraints, 'numerical_settings': SETTINGS.copy()}


def build_problem(config):
    """Reuse the core affine state matrices, objective and validation."""
    return build_discrete_problem(**deepcopy(config))


def feasible(metrics, tolerance=TOLERANCE):
    """Check load, recovery, ramp and fatigue violations in their original units."""
    return all(metrics[key] is None or metrics[key] <= tolerance for key in
               ['max_bound_violation', 'max_fatigue_violation',
                'max_recovery_violation', 'max_daily_load_change_violation'])


def evaluate_schedule(config, interval_load):
    """Independently simulate n decisions, appending one bookkeeping value."""
    load = np.asarray(interval_load, dtype=float)
    if load.shape != (len(config['time'])-1,) or not np.all(np.isfinite(load)):
        raise ValueError('expected one finite load per effective interval')
    trajectory = simulate(config['time'], np.r_[load, load[-1]], config['parameters'],
                          config['initial_state'], config['numerical_settings'])
    metrics = summarize(trajectory, config['objective'], config['bounds'],
                        config['numerical_settings'], constraints=config['constraints'])
    return trajectory, metrics


def solve_nominal(config, initial_control=None):
    """Call the unchanged core SLSQP; an optional warm start has n entries."""
    options = OPTIONS.copy()
    if initial_control is not None:
        options['initial_control'] = np.asarray(initial_control, dtype=float)
    return solve_improved(**deepcopy(config), options=options)


def linear_feasible_point(problem, lower=None, upper=None):
    """Find a feasible point, including boundary constraints the core lacks."""
    lower = problem['lower_bounds'] if lower is None else lower
    upper = problem['upper_bounds'] if upper is None else upper
    if np.any(lower > upper):
        return None
    matrix, rhs = problem['constraint_matrix'], problem['constraint_upper']
    result = linprog(np.zeros(problem['n_variables']), A_ub=matrix if len(rhs) else None,
                     b_ub=rhs if len(rhs) else None, bounds=list(zip(lower, upper)),
                     method='highs')
    return result.x if result.success else None


def solve_with_previous_load(config, previous_load, initial_control=None):
    """Small rolling-horizon solver with |w[0]-previous actual load| <= D.

    The core builder supplies all mathematics. An LP checks feasibility before
    SLSQP; failure is returned explicitly without changing any restriction.
    """
    if previous_load is None or 'max_daily_load_change' not in config['constraints']:
        return solve_nominal(config, initial_control)
    if not np.isfinite(previous_load):
        raise ValueError('previous_load must be finite')
    start = perf_counter()
    problem = build_problem(config)
    lower, upper = problem['lower_bounds'].copy(), problem['upper_bounds'].copy()
    limit = config['constraints']['max_daily_load_change']
    lower[0] = max(lower[0], previous_load-limit)
    upper[0] = min(upper[0], previous_load+limit)
    # A core solution may exceed a binding ramp by ~1e-12 pp. HiGHS requires
    # ordered bounds even for that roundoff. Snap only a <=1e-9 pp conflict;
    # the independent boundary acceptance test still uses the original 1e-6.
    if 0 < lower[0]-upper[0] <= 1e-9:
        lower[0] = upper[0]
    point = linear_feasible_point(problem, lower, upper)
    if point is None:
        return {'converged': False, 'status': 'infeasible_previous_load_or_state',
                'trajectory': None, 'metrics': None, 'iterations': 0,
                'diagnostics': {'runtime_seconds': perf_counter()-start}}
    if initial_control is not None:
        guess = np.asarray(initial_control, dtype=float)
        if guess.shape != point.shape or not np.all(np.isfinite(guess)):
            raise ValueError('initial_control must match the remaining intervals')
        candidate = np.clip(guess, lower, upper)
        if np.all(problem['constraint_matrix']@candidate <= problem['constraint_upper']+1e-9):
            point = candidate
    matrix, rhs = problem['constraint_matrix'], problem['constraint_upper']
    scale = np.maximum(1., np.maximum(np.max(abs(matrix*100), axis=1), abs(rhs))) if len(rhs) else rhs
    inequalities = [LinearConstraint(matrix*100/scale[:, None], -np.inf, rhs/scale)] if len(rhs) else []
    def fun(x):
        value, gradient = objective_value_and_gradient(problem, 100*x)
        return -value/100, -gradient
    # Zero ramp and a fixed first load imply exactly one possible schedule.
    if limit == 0:
        load, success, message, iterations = point, True, 'constant schedule fixed by boundary', 0
    else:
        result = minimize(fun, point/100, jac=True, method='SLSQP',
                          bounds=Bounds(lower/100, upper/100), constraints=inequalities,
                          options={'ftol': OPTIONS['ftol'], 'maxiter': OPTIONS['max_iterations']})
        load, success, message, iterations = result.x*100, result.success, result.message, result.nit
    trajectory, metrics = evaluate_schedule(config, load)
    boundary = max(0., abs(load[0]-previous_load)-limit)
    accepted = bool(success and feasible(metrics) and boundary <= TOLERANCE)
    return {'converged': accepted, 'status': 'converged' if accepted else 'failed_or_infeasible',
            'trajectory': trajectory, 'metrics': metrics, 'iterations': iterations,
            'diagnostics': {'runtime_seconds': perf_counter()-start,
                            'boundary_violation': boundary, 'solver_message': str(message)}}
