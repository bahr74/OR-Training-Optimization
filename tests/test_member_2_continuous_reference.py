"""Regression checks for the competition horizon in supplementary Eq. S25."""

import numpy as np
import pytest
from scipy.integrate import quad
from scripts.member_2_analysis import _paper_continuous_control, _discrete_analytical_control
from src.model import athlete_parameters


@pytest.mark.parametrize('athlete', ['athlete_1', 'athlete_2'])
@pytest.mark.parametrize('horizon', [64.0, 128.0, 173.5])
def test_midpoints_use_the_explicit_competition_horizon(athlete, horizon):
    parameters = athlete_parameters(athlete)
    time = np.linspace(0, horizon, 65)
    midpoints = (time[:-1] + time[1:])/2
    actual = _paper_continuous_control(midpoints, parameters, .0003, 0, 100, horizon)
    # Independent scalar transcription of S22-S25, with terminal adjoint signs.
    expected = []
    for point in midpoints:
        lambda1 = np.exp(-(horizon-point)/parameters['tau1'])
        lambda2 = -np.exp(-(horizon-point)/parameters['tau2'])
        value = (parameters['k1']*lambda1 + parameters['k2']*lambda2)/.0006
        expected.append(max(0, min(value, 100)))
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12)
    # The same evaluation point must not change when other sample points change.
    single = _paper_continuous_control([midpoints[0]], parameters, .0003, 0, 100, horizon)
    assert single[0] == actual[0]


def test_published_daily_first_midpoint_reference():
    value = _paper_continuous_control([.5], athlete_parameters('athlete_1'),
                                    .0003, 0, 100, terminal_time=128)
    assert value[0] == pytest.approx(10.151569874497229, abs=1e-12)


@pytest.mark.parametrize('athlete', ['athlete_1', 'athlete_2'])
def test_grid_refinement_approaches_fixed_horizon_continuous_control(athlete):
    parameters = athlete_parameters(athlete)
    horizon = 160.0
    errors = []
    for step in [1., .5, .25, .125]:
        time = np.linspace(0, horizon, int(horizon/step)+1)
        midpoint = (time[:-1]+time[1:])/2
        # Unclipped interior expression: averaging a smooth kernel has second-order error.
        continuous = _paper_continuous_control(midpoint, parameters, .01, -1e6, 1e6, horizon)
        interval = _discrete_analytical_control(time, parameters, .01, -1e6, 1e6)
        errors.append(np.sqrt(np.mean((interval-continuous)**2)))
    assert np.all(np.diff(errors) < 0)
    assert np.all(np.array(errors[:-1])/np.array(errors[1:]) > 3.9)
    # Independent integration of the continuous kernel over an interval.
    start, end = 40., 41.
    kernel = lambda s: (parameters['k1']*np.exp((s-horizon)/parameters['tau1'])
                        - parameters['k2']*np.exp((s-horizon)/parameters['tau2']))/.02
    average = quad(kernel, start, end, epsabs=1e-12)[0]/(end-start)
    discrete = _discrete_analytical_control(np.array([0., start, end, horizon]),
                                           parameters, .01, -1e6, 1e6)
    assert discrete[1] == pytest.approx(average, abs=1e-12)
