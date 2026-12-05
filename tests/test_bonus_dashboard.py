"""Native Streamlit app loading, supported run and useful input failure."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('method',['Traditional training','Original FBSM','Constrained SLSQP',
    'Multi-objective LP','Robust SLSQP','Rolling horizon','AI raw prediction','AI-assisted SLSQP'])
def test_each_supported_backend_loads_and_displays_a_result(method):
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=60).run()
    app.selectbox[1].select(method)
    app.button[0].click().run()
    assert not app.exception
    assert not app.error
    assert len(app.metric)==4


def test_dashboard_load_and_supported_slsqp_run():
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=45).run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception
    assert len(app.metric)==4


def test_dashboard_reports_unsupported_traditional_horizon():
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=45).run()
    app.selectbox[1].select('Traditional training')
    app.number_input[0].set_value(64)
    app.button[0].click().run()
    assert not app.exception
    assert any('128 days' in error.value for error in app.error)
