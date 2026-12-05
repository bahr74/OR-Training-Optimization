"""Mathematical objective and dominance tests, separate from published results."""
import numpy as np
import pytest
from src.bonus.common import default_configuration, feasible
from src.bonus.multi_objective import solve_epsilon,pareto_indices,pareto_frontier


def test_pure_performance_does_not_depend_on_reporting_penalty():
    config=default_configuration(horizon=30)
    first=solve_epsilon(config,120.)
    config['objective']['A']=.03
    second=solve_epsilon(config,120.)
    assert first['converged'] and second['converged']
    np.testing.assert_allclose(first['trajectory']['training_load'],second['trajectory']['training_load'],atol=1e-8)
    assert first['metrics']['objective_value'] != second['metrics']['objective_value']


def test_monotonic_frontier_and_actual_fatigue():
    result=pareto_frontier(default_configuration(horizon=30),[0.,50.,100.,200.])
    assert all(r['converged'] and feasible(r['metrics']) for r in result['results'])
    p=[r['metrics']['final_performance'] for r in result['results']]
    assert np.all(np.diff(p)>=-1e-6)
    for row in result['results']:
        assert row['metrics']['max_fatigue']<=row['fatigue_ceiling']+1e-6
    assert set(result['selected'])=={'balanced','low_fatigue','high_performance'}


def test_dominance_and_duplicate_filtering():
    assert pareto_indices([1.,1.,2.,1.5,3.],[1.,1.+1e-8,2.,3.,4.])==[0,2,4]
    with pytest.raises(ValueError):pareto_indices([np.nan],[1.])


def test_initial_fatigue_can_make_an_epsilon_infeasible():
    config=default_configuration(horizon=10);config['initial_state']['fatigue']=10.
    assert solve_epsilon(config,5.)['status']=='infeasible'
