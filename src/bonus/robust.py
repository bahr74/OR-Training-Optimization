"""Finite-scenario max-min J optimization with a single common schedule."""

from copy import deepcopy
from time import perf_counter
import numpy as np
from scipy.optimize import minimize, Bounds, LinearConstraint
from src.improvement import objective_value_and_gradient
from src.bonus.common import build_problem, evaluate_schedule, feasible, linear_feasible_point


def recovery_scenarios(parameters):
    """Hypothetical +/-20% fatigue-decay times; these are not confidence limits."""
    return [{'name': name, 'parameters': {**parameters, 'tau2': parameters['tau2']*factor}}
            for name, factor in [('nominal', 1.), ('faster_recovery', .8), ('slower_recovery', 1.2)]]


def evaluate_scenarios(config, interval_load, scenarios):
    """Simulate exactly the same schedule under each supplied parameter set."""
    rows = []
    for scenario in scenarios:
        settings = deepcopy(config)
        settings['parameters'] = scenario['parameters'].copy()
        trajectory, metrics = evaluate_schedule(settings, interval_load)
        rows.append({'scenario': scenario['name'], 'trajectory': trajectory,
                     'metrics': metrics, 'feasible': feasible(metrics)})
    return rows


def solve_robust(config, scenarios):
    """Maximize z subject to z <= J_s(w) and all scenario-wise restrictions.

    Scaled variables are x=w/100 and q=z/100. All model coefficients come from
    the existing builder; the absolute fatigue ceiling stays fixed in config.
    """
    if not scenarios or len({s['name'] for s in scenarios}) != len(scenarios):
        raise ValueError('provide at least one uniquely named uncertainty scenario')
    start = perf_counter()
    problems = []
    for scenario in scenarios:
        settings = deepcopy(config)
        settings['parameters'] = scenario['parameters'].copy()
        problems.append(build_problem(settings))
    problem = deepcopy(problems[0])
    problem['constraint_matrix'] = np.vstack([p['constraint_matrix'] for p in problems])
    problem['constraint_upper'] = np.concatenate([p['constraint_upper'] for p in problems])
    lower = np.max([p['lower_bounds'] for p in problems], axis=0)
    upper = np.min([p['upper_bounds'] for p in problems], axis=0)
    point = linear_feasible_point(problem, lower, upper)
    if point is None:
        return {'converged': False, 'status': 'infeasible_scenario_intersection',
                'trajectory': None, 'evaluations': []}
    initial_z = min(objective_value_and_gradient(p, point)[0] for p in problems)
    initial = np.r_[point/100, initial_z/100]
    matrix, rhs = problem['constraint_matrix'], problem['constraint_upper']
    row_scale = np.maximum(1., np.maximum(np.max(abs(matrix*100), axis=1), abs(rhs))) if len(rhs) else rhs
    constraints = []
    if len(rhs):
        constraints.append(LinearConstraint(np.c_[matrix*100/row_scale[:, None],
                                                  np.zeros(len(rhs))], -np.inf, rhs/row_scale))
    def epigraph(x):
        return np.array([objective_value_and_gradient(p, 100*x[:-1])[0]/100-x[-1]
                         for p in problems])
    def epigraph_jacobian(x):
        return np.array([np.r_[objective_value_and_gradient(p, 100*x[:-1])[1], -1.]
                         for p in problems])
    constraints.append({'type': 'ineq', 'fun': epigraph, 'jac': epigraph_jacobian})
    gradient = np.r_[np.zeros(problem['n_variables']), -1.]
    result = minimize(lambda x: -x[-1], initial, jac=lambda x: gradient,
                      method='SLSQP', bounds=Bounds(np.r_[lower/100, -np.inf],
                                                   np.r_[upper/100, np.inf]),
                      constraints=constraints, options={'ftol': 1e-11, 'maxiter': 1000})
    load = result.x[:-1]*100
    evaluations = evaluate_scenarios(config, load, scenarios)
    worst = min(row['metrics']['objective_value'] for row in evaluations)
    gap = max(0., float(result.x[-1]*100-worst))
    accepted = bool(result.success and all(row['feasible'] for row in evaluations) and gap <= 1e-6)
    trajectory, metrics = evaluate_schedule(config, load)
    return {'converged': accepted, 'status': 'converged' if accepted else 'failed_or_infeasible',
            'trajectory': trajectory, 'metrics': metrics, 'evaluations': evaluations,
            'worst_case_objective': worst, 'auxiliary_objective': float(result.x[-1]*100),
            'epigraph_violation': gap, 'iterations': result.nit,
            'runtime_seconds': perf_counter()-start, 'solver_message': result.message}
