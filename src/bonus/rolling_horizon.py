"""Daily adaptation without knowledge of future exogenous disturbances."""

from copy import deepcopy
from time import perf_counter
import numpy as np
from src.model import simulate
from src.bonus.common import (solve_nominal, solve_with_previous_load,
                              evaluate_schedule, feasible)


def remaining_configuration(config, executed_days, state):
    """Translate original one-based recovery days to the remaining local grid."""
    remaining = deepcopy(config)
    remaining['time'] = np.asarray(config['time'][executed_days:], dtype=float)
    remaining['initial_state'] = state.copy()
    constraints = remaining['constraints']
    if 'recovery_days' in constraints:
        days = [int(day-executed_days) for day in constraints['recovery_days'] if day > executed_days]
        if days:
            constraints['recovery_days'] = days
        else:
            constraints.pop('recovery_days')
            constraints.pop('recovery_max_load')
    return remaining


def disturbed_load(planned, day, disturbances):
    """Apply only today's observed rule; clip physical model domain explicitly.

    Rules are factor/offset or a prescribed actual value. Domain clipping to
    [0,100] is logged separately and is not a repair of scheduling constraints.
    """
    rule = disturbances.get(day, {})
    raw = float(rule.get('actual', planned*rule.get('factor', 1.)+rule.get('offset', 0.)))
    if not np.isfinite(raw):
        raise ValueError('disturbed load must be finite')
    return float(np.clip(raw, 0., 100.)), raw


def execute_training(config, disturbances=None, adaptive=True):
    """Execute one day, update exact states, then replan to the fixed end date.

    If replanning fails, stop and return an incomplete outcome. Violations
    already caused by a disturbance remain recorded; no state reset or silent
    constraint relaxation is performed. Future rules never reach the planner.
    """
    start = perf_counter()
    disturbances = {} if disturbances is None else deepcopy(disturbances)
    grid = np.asarray(config['time'])
    if not np.all(np.diff(grid) == 1.):
        raise ValueError('rolling horizon requires daily intervals')
    n = len(grid)-1
    if any(isinstance(d, bool) or not isinstance(d, int) or d < 1 or d > n for d in disturbances):
        raise ValueError('disturbance days must be one-based effective training days')
    initial = solve_nominal(config)
    if not initial['converged']:
        return {'complete': False, 'status': 'initial_plan_failed', 'events': [],
                'trajectory': None, 'metrics': None, 'initial_result': initial}
    initial_load = initial['trajectory']['training_load'][:-1].copy()
    plan = initial_load.copy()
    state = config['initial_state'].copy()
    executed, daily, events = [], [], []
    for i in range(n):
        if adaptive and i > 0:
            remaining = remaining_configuration(config, i, state)
            result = solve_with_previous_load(remaining, executed[-1], plan[1:])
            events.append({'day': i+1, 'competition_day': float(grid[-1]),
                           'remaining_intervals': n-i, 'status': result['status'],
                           'converged': result['converged'], 'iterations': result['iterations'],
                           'runtime_seconds': result['diagnostics']['runtime_seconds'],
                           'solver_message': result['diagnostics'].get('solver_message'),
                           'boundary_violation': result['diagnostics'].get('boundary_violation'),
                           'initial_fitness': state['fitness'], 'initial_fatigue': state['fatigue'],
                           'performance_offset': state['performance_offset']})
            if not result['converged']:
                break
            plan = result['trajectory']['training_load'][:-1].copy()
        intended = float(plan[0] if adaptive else initial_load[i])
        actual, raw = disturbed_load(intended, i+1, disturbances)
        # One interval, one effective load; original fixed competition date stays.
        step = simulate(grid[i:i+2], np.array([actual, actual]), config['parameters'],
                        state, config['numerical_settings'])
        state = {'fitness': float(step['fitness'][-1]), 'fatigue': float(step['fatigue'][-1]),
                 'performance_offset': state['performance_offset']}
        restrictions = config['constraints']
        ramp_violation = max(0., abs(actual-executed[-1])-restrictions.get('max_daily_load_change',100.)) if executed else 0.
        fatigue_violation = max(0.,state['fatigue']-restrictions.get('max_fatigue',np.inf))
        recovery_violation = max(0.,actual-restrictions['recovery_max_load']) if i+1 in restrictions.get('recovery_days',[]) else 0.
        bound_violation = max(0.,config['bounds']['lower']-actual,actual-config['bounds']['upper'])
        executed.append(actual)
        daily.append({'day': i+1, 'initial_plan': float(initial_load[i]), 'planned': intended,
                      'actual': actual, 'unclipped_actual': raw,
                      'domain_clipped': actual != raw, 'fitness': state['fitness'],
                      'fatigue': state['fatigue'], 'performance': float(step['performance'][-1]),
                      'disturbed_today': i+1 in disturbances,
                      'ramp_violation':ramp_violation,'fatigue_violation':fatigue_violation,
                      'recovery_violation':recovery_violation,'bound_violation':bound_violation,
                      'violation_today':max(ramp_violation,fatigue_violation,recovery_violation,bound_violation)>1e-6})
    complete = len(executed) == n
    if complete:
        trajectory, metrics = evaluate_schedule(config, executed)
    elif executed:
        partial = remaining_configuration(config, 0, config['initial_state'])
        partial['time'] = grid[:len(executed)+1]
        days = [d for d in partial['constraints'].get('recovery_days', []) if d <= len(executed)]
        if 'recovery_days' in partial['constraints']:
            if days:
                partial['constraints']['recovery_days'] = days
            else:
                partial['constraints'].pop('recovery_days')
                partial['constraints'].pop('recovery_max_load')
        trajectory, metrics = evaluate_schedule(partial, executed)
    else:
        trajectory, metrics = None, None
    return {'complete': complete, 'status': 'completed' if complete else 'stopped_infeasible_or_failed',
            'trajectory': trajectory, 'metrics': metrics, 'daily': daily, 'events': events,
            'executed_days': len(executed), 'initial_plan': initial_load,
            'terminal_performance': metrics['final_performance'] if complete else None,
            'full_horizon_objective': metrics['objective_value'] if complete else None,
            'executed_feasible': feasible(metrics) if metrics else False,
            'runtime_seconds': perf_counter()-start,
            'failure_policy': 'stop on failed replan; retain partial execution and violations'}
