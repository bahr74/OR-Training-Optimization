"""Epsilon-constraint LP for terminal performance versus peak modeled fatigue."""

from copy import deepcopy
import numpy as np
from scipy.optimize import linprog
from src.bonus.common import build_problem, evaluate_schedule, feasible

PERFORMANCE_TOLERANCE = 1e-6
FATIGUE_TOLERANCE = 1e-6


def solve_epsilon(config, fatigue_ceiling):
    """Maximize pure p(T), then minimize peak fatigue at that performance.

    A is retained only for reporting J. Stage two allows at most 1e-7 a.u.
    performance loss for numerical lexicographic optimization.
    """
    config = deepcopy(config)
    config['constraints']['max_fatigue'] = float(fatigue_ceiling)
    problem = build_problem(config)
    matrix, rhs = problem['constraint_matrix'], problem['constraint_upper']
    bounds = list(zip(problem['lower_bounds'], problem['upper_bounds']))
    result = linprog(-problem['objective_linear'], A_ub=matrix if len(rhs) else None,
                     b_ub=rhs if len(rhs) else None, bounds=bounds, method='highs')
    if not result.success:
        return {'converged': False, 'status': 'infeasible' if result.status == 2 else 'LP_failed',
                'fatigue_ceiling': float(fatigue_ceiling), 'message': result.message}
    linear_optimum = float(problem['objective_linear']@result.x)
    # z >= every fatigue node; preserve the primary maximum to 1e-7 a.u.
    n = problem['n_variables']
    secondary_matrix = np.vstack([
        np.c_[matrix, np.zeros(len(rhs))],
        np.c_[problem['fatigue_matrix'], -np.ones(n+1)],
        np.r_[-problem['objective_linear'], 0.][None, :]])
    secondary_rhs = np.r_[rhs, -problem['fatigue_offset'], -linear_optimum+1e-7]
    secondary = linprog(np.r_[np.zeros(n), 1.], A_ub=secondary_matrix,
                        b_ub=secondary_rhs, bounds=bounds+[(0., float(fatigue_ceiling))],
                        method='highs')
    if not secondary.success:
        return {'converged': False, 'status': 'secondary_LP_failed',
                'fatigue_ceiling': float(fatigue_ceiling), 'message': secondary.message}
    trajectory, metrics = evaluate_schedule(config, secondary.x[:-1])
    primary_performance = (linear_optimum+problem['objective_constant']+
                           problem['initial_state']['performance_offset'])
    loss = primary_performance-metrics['final_performance']
    accepted = feasible(metrics) and abs(loss) <= PERFORMANCE_TOLERANCE
    return {'converged': accepted, 'status': 'converged' if accepted else 'verification_failed',
            'fatigue_ceiling': float(fatigue_ceiling), 'trajectory': trajectory,
            'metrics': metrics, 'primary_linear_optimum': linear_optimum,
            'primary_performance_optimum':primary_performance,'lexicographic_performance_loss':loss,
            'lexicographic_performance_tolerance': 1e-7,
            'objective_semantics': 'maximize terminal performance, then minimize peak fatigue'}


def pareto_indices(performance, fatigue, performance_tolerance=PERFORMANCE_TOLERANCE,
                   fatigue_tolerance=FATIGUE_TOLERANCE):
    """Remove duplicate/dominated points; maximize performance, minimize fatigue."""
    p, u = np.asarray(performance, float), np.asarray(fatigue, float)
    if p.shape != u.shape or p.ndim != 1 or not np.all(np.isfinite(np.r_[p, u])):
        raise ValueError('performance and fatigue must be matching finite vectors')
    keep = []
    for i in range(len(p)):
        duplicate = any(abs(p[i]-p[j]) <= performance_tolerance and
                        abs(u[i]-u[j]) <= fatigue_tolerance for j in keep)
        dominated = any(j != i and p[j] >= p[i]-performance_tolerance and
                        u[j] <= u[i]+fatigue_tolerance and
                        (p[j] > p[i]+performance_tolerance or u[j] < u[i]-fatigue_tolerance)
                        for j in range(len(p)))
        if not duplicate and not dominated:
            keep.append(i)
    return sorted(keep, key=lambda i: u[i])


def pareto_frontier(config, ceilings):
    """Return tested LP outcomes, a dominance-checked sample and selected points."""
    results = [solve_epsilon(config, ceiling) for ceiling in ceilings]
    valid = [i for i, r in enumerate(results) if r['converged']]
    selected = pareto_indices([results[i]['metrics']['final_performance'] for i in valid],
                              [results[i]['metrics']['max_fatigue'] for i in valid])
    indices = [valid[i] for i in selected]
    if not indices:
        return {'results': results, 'frontier_indices': [], 'selected': {}}
    p = np.array([results[i]['metrics']['final_performance'] for i in indices])
    u = np.array([results[i]['metrics']['max_fatigue'] for i in indices])
    p_range, u_range = max(np.ptp(p), 1e-12), max(np.ptp(u), 1e-12)
    distance = np.hypot((max(p)-p)/p_range, (u-min(u))/u_range)
    return {'results': results, 'frontier_indices': indices,
            'selected': {'low_fatigue': indices[int(np.argmin(u))],
                         'high_performance': indices[int(np.argmax(p))],
                         'balanced': indices[int(np.argmin(distance))]},
            'balanced_rule': 'nearest normalized ideal point among sampled nondominated outcomes'}
