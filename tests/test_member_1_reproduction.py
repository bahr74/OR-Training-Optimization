"""Published-result reproduction limitation; separate from model correctness."""

import numpy as np
import pytest
from src.data_loader import load_workbook_data, reference_scenario
from src.model import athlete_parameters, simulate


@pytest.mark.source_reproduction
@pytest.mark.xfail(
    strict=True,
    reason='Documented source limitation: continuous right holds do not exactly reproduce OCT workbook states',
)
def test_unresolved_continuous_source_reproduction():
    data, _ = load_workbook_data('data/raw/Supplementary data.xlsx')
    reference = reference_scenario(data, 'athlete_1_oct_lb0')
    settings = {'method': 'exact', 'control': 'right', 'time_unit': 'day',
                'load_unit': 'percent', 'state_unit': 'arbitrary'}
    result = simulate(
        reference.time_days, reference.training_load_pct,
        athlete_parameters('athlete_1'),
        {'fitness': 0., 'fatigue': 0., 'performance_offset': 0.}, settings,
    )
    np.testing.assert_allclose(result['fitness'], reference.fitness, rtol=0, atol=1e-8)
