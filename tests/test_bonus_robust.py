"""Shared-schedule robust formulation and independent scenario evaluation."""
import numpy as np
import pytest
from src.bonus.common import default_configuration,solve_nominal,evaluate_schedule
from src.bonus.robust import solve_robust,recovery_scenarios


@pytest.mark.parametrize('athlete',['athlete_1','athlete_2'])
def test_single_scenario_equivalence(athlete):
    config=default_configuration(athlete,30)
    nominal=solve_nominal(config)
    robust=solve_robust(config,[{'name':'nominal','parameters':config['parameters']}])
    assert robust['converged']
    assert abs(robust['metrics']['objective_value']-nominal['metrics']['objective_value'])<1e-5
    np.testing.assert_allclose(robust['trajectory']['training_load'],nominal['trajectory']['training_load'],atol=.05)


def test_one_common_schedule_feasible_for_all_scenarios():
    config=default_configuration(horizon=40);config['constraints']['max_fatigue']=200.
    scenarios=recovery_scenarios(config['parameters']);result=solve_robust(config,scenarios)
    assert result['converged']
    common=result['trajectory']['training_load']
    values=[]
    for row,scenario in zip(result['evaluations'],scenarios):
        assert row['feasible']
        np.testing.assert_array_equal(row['trajectory']['training_load'],common)
        adjusted={**config,'parameters':scenario['parameters']}
        _,metrics=evaluate_schedule(adjusted,common[:-1])
        values.append(metrics['objective_value'])
        assert metrics['max_fatigue']<=200.+1e-6
    assert result['worst_case_objective']==pytest.approx(min(values),abs=1e-8)
    assert result['epigraph_violation']<1e-6


def test_infeasible_intersection_is_reported():
    config=default_configuration(horizon=10);config['initial_state']['fatigue']=20.
    config['constraints']['max_fatigue']=10.
    result=solve_robust(config,recovery_scenarios(config['parameters']))
    assert not result['converged'] and result['trajectory'] is None
