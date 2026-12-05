"""Daily states, calendar, causality and explicit adaptive failure handling."""
import numpy as np
import pytest
from src.bonus.common import default_configuration,solve_with_previous_load
from src.bonus.rolling_horizon import execute_training,remaining_configuration,disturbed_load
from src.model import simulate


def test_no_disturbance_agrees_with_original_schedule():
    config=default_configuration(horizon=30);result=execute_training(config)
    assert result['complete'] and result['executed_days']==30
    np.testing.assert_allclose(result['trajectory']['training_load'][:-1],result['initial_plan'],atol=.05)
    assert len(result['events'])==29
    assert result['events'][-1]['remaining_intervals']==1
    assert all(e['competition_day']==30 for e in result['events'])


def test_nonzero_initial_states_and_offset_survive_every_step():
    config=default_configuration(horizon=9)
    config['initial_state']={'fitness':50.,'fatigue':10.,'performance_offset':7.}
    result=execute_training(config,{2:{'actual':15.}})
    assert result['complete']
    direct=simulate(config['time'],result['trajectory']['training_load'],config['parameters'],
                    config['initial_state'],config['numerical_settings'])
    np.testing.assert_allclose([row['fitness'] for row in result['daily']],direct['fitness'][1:],atol=1e-9)
    np.testing.assert_allclose([row['performance'] for row in result['daily']],direct['performance'][1:],atol=1e-9)
    assert all(e['performance_offset']==7. for e in result['events'])


def test_recovery_calendar_is_reindexed_without_shifting_competition():
    config=default_configuration(horizon=21)
    remaining=remaining_configuration(config,8,config['initial_state'])
    assert remaining['constraints']['recovery_days']==[6,13]
    assert remaining['time'][0]==8 and remaining['time'][-1]==21


def test_previous_day_boundary_enforced_and_infeasibility_reported():
    config=default_configuration(horizon=3)
    config['constraints']={'max_daily_load_change':10.}
    result=solve_with_previous_load(config,40.)
    assert result['converged']
    assert abs(result['trajectory']['training_load'][0]-40.)<=10.+1e-6
    config['constraints'].update(recovery_days=[1],recovery_max_load=20.)
    result=solve_with_previous_load(config,80.)
    assert not result['converged'] and result['trajectory'] is None


def test_binding_boundary_roundoff_does_not_create_false_infeasibility():
    config=default_configuration(horizon=2)
    config['constraints']={'max_daily_load_change':30.,'recovery_days':[1],'recovery_max_load':20.}
    result=solve_with_previous_load(config,50.+1e-12)
    assert result['converged'] and result['diagnostics']['boundary_violation']<1e-9


def test_disturbance_failure_stops_without_fake_terminal_outcome():
    result=execute_training(default_configuration(horizon=14),{6:{'actual':95.}})
    assert not result['complete'] and result['executed_days']==6
    assert result['terminal_performance'] is None and result['full_horizon_objective'] is None
    assert not result['events'][-1]['converged']
    assert result['metrics']['max_daily_load_change_violation']>0


def test_future_disturbances_cannot_change_earlier_plans():
    config=default_configuration(horizon=14)
    first=execute_training(config,{12:{'actual':5.}})
    second=execute_training(config,{12:{'actual':95.}})
    np.testing.assert_allclose([r['planned'] for r in first['daily'][:12]],
                               [r['planned'] for r in second['daily'][:12]],atol=1e-8)


def test_single_final_interval_is_not_counted_twice():
    result=execute_training(default_configuration(horizon=1),{1:{'actual':20.}})
    assert result['complete'] and len(result['daily'])==1 and not result['events']
    assert result['metrics']['cumulative_load']==pytest.approx(20.)
    assert disturbed_load(90.,1,{1:{'offset':30.}})==(100.,120.)
