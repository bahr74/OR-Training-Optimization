"""Member 2 tests for the original schedule and discrete FBSM."""

import numpy as np
import pytest

from src.baseline import solve_fbsm, traditional_training_load
from src.model import athlete_parameters, simulate


SETTINGS = {
    'method': 'exact',
    'control': 'left',
    'time_unit': 'day',
    'load_unit': 'percent',
    'state_unit': 'arbitrary',
}
INITIAL = {'fitness': 0.0, 'fatigue': 0.0, 'performance_offset': 0.0}
OBJECTIVE = {
    'A': 0.0003,
    'definition': 'terminal_fitness_minus_fatigue_minus_squared_load_integral',
}


def _options(initial_control=50.0, relaxation=0.5, tolerance=1e-8, max_iterations=500):
    return {
        'initial_control': initial_control,
        'relaxation': relaxation,
        'tolerance': tolerance,
        'max_iterations': max_iterations,
    }


def _discrete_optimum(time, parameters, penalty, lower, upper):
    """Independent closed-form optimum of the exact left-held discrete problem."""
    intervals = np.diff(time)
    terminal_time = time[-1]
    fitness_gain = parameters['k1'] * parameters['tau1'] * (
        np.exp((time[1:] - terminal_time) / parameters['tau1'])
        - np.exp((time[:-1] - terminal_time) / parameters['tau1']))
    fatigue_gain = parameters['k2'] * parameters['tau2'] * (
        np.exp((time[1:] - terminal_time) / parameters['tau2'])
        - np.exp((time[:-1] - terminal_time) / parameters['tau2']))
    return np.clip((fitness_gain - fatigue_gain) / (2 * penalty * intervals),
                   lower, upper)


def _objective(time, load, parameters, initial_state, penalty):
    trajectory = simulate(time, np.r_[load, load[-1]], parameters, initial_state, SETTINGS)
    integral = np.dot(np.diff(time), load * load)
    return trajectory['fitness'][-1] - trajectory['fatigue'][-1] - penalty * integral


def test_traditional_schedule_uses_paper_taper_and_terminal_bookkeeping():
    time = np.arange(129, dtype=float)
    load = traditional_training_load(time)
    assert load.shape == (129,)
    np.testing.assert_array_equal(load[:120], 100.0)
    np.testing.assert_allclose(load[120:128], [91.25, 82.5, 73.75, 65.0,
                                                56.25, 47.5, 38.75, 30.0])
    assert load[-1] == load[-2] == 30.0
    with pytest.raises(ValueError, match='daily 0..128 grid'):
        traditional_training_load(np.arange(128, dtype=float))


@pytest.mark.parametrize('athlete,lower', [
    ('athlete_1', 0.0), ('athlete_1', 20.0), ('athlete_1', 40.0),
    ('athlete_2', 0.0), ('athlete_2', 20.0), ('athlete_2', 40.0),
])
def test_fbsm_converges_to_independent_discrete_optimum(athlete, lower):
    time = np.arange(129, dtype=float)
    parameters = athlete_parameters(athlete)
    bounds = {'lower': lower, 'upper': 100.0}
    result = solve_fbsm(
        time, parameters, INITIAL, OBJECTIVE, bounds, SETTINGS, _options())

    assert result['converged']
    assert result['status'] == 'converged'
    assert result['iterations'] < 500
    assert result['diagnostics']['evaluation_status'] == 'not_evaluated'
    assert result['metrics'] is None
    assert result['diagnostics']['adjoint_terminal_fitness'] == 1.0
    assert result['diagnostics']['adjoint_terminal_fatigue'] == -1.0
    assert result['diagnostics']['max_fixed_point_residual_pct'] < 1e-8
    assert result['diagnostics']['max_constraint_violation_pct'] == 0.0

    trajectory = result['trajectory']
    expected = _discrete_optimum(time, parameters, OBJECTIVE['A'], lower, 100.0)
    np.testing.assert_allclose(trajectory['training_load'][:-1], expected,
                               rtol=0.0, atol=2e-8)
    assert trajectory['training_load'][-1] == trajectory['training_load'][-2]
    recomputed = _objective(
        time, trajectory['training_load'][:-1], parameters, INITIAL, OBJECTIVE['A'])
    assert result['objective_value'] == pytest.approx(recomputed, abs=1e-10)


def test_discrete_control_gradient_matches_finite_difference():
    time = np.array([0.0, 0.5, 1.5, 3.0])
    parameters = athlete_parameters('athlete_1')
    load = np.array([30.0, 45.0, 60.0])
    step = 1e-4
    for index, interval in enumerate(np.diff(time)):
        upper_load = load.copy()
        lower_load = load.copy()
        upper_load[index] += step
        lower_load[index] -= step
        finite_difference = (
            _objective(time, upper_load, parameters, INITIAL, OBJECTIVE['A'])
            - _objective(time, lower_load, parameters, INITIAL, OBJECTIVE['A'])
        ) / (2 * step)
        fitness_gain = parameters['k1'] * parameters['tau1'] * (
            np.exp((time[index + 1] - time[-1]) / parameters['tau1'])
            - np.exp((time[index] - time[-1]) / parameters['tau1']))
        fatigue_gain = parameters['k2'] * parameters['tau2'] * (
            np.exp((time[index + 1] - time[-1]) / parameters['tau2'])
            - np.exp((time[index] - time[-1]) / parameters['tau2']))
        exact_gradient = (fitness_gain - fatigue_gain
                          - 2 * OBJECTIVE['A'] * interval * load[index])
        assert finite_difference == pytest.approx(exact_gradient, rel=2e-7, abs=2e-7)


def test_nonconverged_run_reports_last_complete_iterate():
    time = np.arange(5, dtype=float)
    options = _options(initial_control=50.0, max_iterations=1)
    result = solve_fbsm(
        time, athlete_parameters('athlete_1'), INITIAL, OBJECTIVE,
        {'lower': 0.0, 'upper': 100.0}, SETTINGS, options)
    assert not result['converged']
    assert result['status'] == 'maximum_iterations_reached'
    assert result['diagnostics']['trajectory_status'] == (
        'complete_for_last_nonconverged_iterate')
    np.testing.assert_array_equal(result['trajectory']['training_load'], 50.0)


@pytest.mark.parametrize('objective,bounds,settings,options', [
    ({'A': 0.0, 'definition': OBJECTIVE['definition']},
     {'lower': 0.0, 'upper': 100.0}, SETTINGS, _options()),
    (OBJECTIVE, {'lower': 101.0, 'upper': 100.0}, SETTINGS, _options()),
    (OBJECTIVE, {'lower': 0.0, 'upper': 100.0},
     {**SETTINGS, 'control': 'right'}, _options()),
    (OBJECTIVE, {'lower': 0.0, 'upper': 100.0}, SETTINGS,
     {**_options(), 'max_iterations': 0}),
    (OBJECTIVE, {'lower': 0.0, 'upper': 100.0}, SETTINGS,
     {**_options(), 'initial_control': np.full(4, 50.0)}),
])
def test_invalid_problem_contract_is_rejected(objective, bounds, settings, options):
    with pytest.raises(ValueError):
        solve_fbsm(np.arange(6, dtype=float), athlete_parameters('athlete_1'),
                   INITIAL, objective, bounds, settings, options)
