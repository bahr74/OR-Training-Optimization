"""Publisher integrity, exact mapping, discrete evidence and unresolved mismatches."""
from pathlib import Path
import numpy as np
import pandas as pd
import openpyxl
import pytest
from src.data_loader import load_workbook_data,scenario_catalog,reference_scenario,source_hashes,export_processed

@pytest.fixture(scope='module')
def data():
    return load_workbook_data('data/raw/Supplementary data.xlsx')[0]


def test_integrity_and_mapping(data):
    assert source_hashes(Path('.'))['data/raw/Supplementary data.xlsx']=='47fefddab44b1d9c4eb9f1783aedd13b4a621a76fa78f61fc109c77fbdde4974'
    catalog=scenario_catalog()
    assert len(catalog)==21 and len(set(x['scenario_id'] for x in catalog))==21
    assert len(data)==2709
    for record in catalog:
        d=reference_scenario(data,record['scenario_id'])
        np.testing.assert_array_equal(d.time_days,np.arange(129))
        np.testing.assert_array_equal(d.source_row,np.arange(4,133))
    assert catalog[12]['athlete_id']=='athlete_2'
    assert catalog[16]['athlete_id']=='athlete_1'
    assert catalog[4]['A']==1 and catalog[10]['A']==.001


def test_partial_fields_and_exact_source_values(data):
    d=reference_scenario(data,'athlete_1_oct_a1')
    assert d[['performance','fitness','fatigue']].isna().all().all()
    d=reference_scenario(data,'athlete_1_oct_a0p0001')
    assert d[['fitness','fatigue']].isna().all().all()
    assert d.performance.notna().all()
    source=openpyxl.load_workbook('data/raw/Supplementary data.xlsx',data_only=True,read_only=True)
    d=reference_scenario(data,'athlete_1_oct_lb20')
    assert d.training_load_pct.iloc[1]==source['Sheet 3']['E5'].value<20
    assert d.training_load_pct.iloc[0]==0
    source.close()


def test_roundtrip_and_errors(data,tmp_path):
    export_processed(data,scenario_catalog(),tmp_path/'processed')
    import csv
    restored=pd.read_csv(tmp_path/'processed/reference_trajectories.csv')
    with (tmp_path/'processed/reference_trajectories.csv').open() as stream:
        values=[float(row['training_load_pct']) for row in csv.DictReader(stream)]
    np.testing.assert_allclose(values,data.training_load_pct,rtol=0,atol=0)
    assert restored.fitness.isna().sum()==data.fitness.isna().sum()
    with pytest.raises(ValueError):reference_scenario(data,'unknown')
    with pytest.raises(ValueError):export_processed(data,[],Path('data/raw'))
    with pytest.raises(ValueError):export_processed(data,[],Path('data/RAW'))
    with pytest.raises(ValueError):export_processed(data,[],Path('REFERENCES'))
    book=openpyxl.Workbook();book.save(tmp_path/'bad.xlsx')
    with pytest.raises(ValueError):load_workbook_data(tmp_path/'bad.xlsx')


@pytest.mark.parametrize('number',[1,2,3,4])
def test_extra_no_oct_states_match_independent_discrete_sum(data,number):
    d=reference_scenario(data,f'athlete_1_extra_no_oct_{number}')
    t=d.time_days.to_numpy();q=d.training_load_pct.to_numpy()
    for field,tau,k in [('fitness',25.,1.),('fatigue',10.,2.)]:
        # Direct sum of all prior daily impulses, independent of propagation loops.
        expected=np.array([sum(k*q[j]*np.exp(-(i-j)/tau) for j in range(1,i+1)) for i in range(len(t))])
        np.testing.assert_allclose(d[field],expected,rtol=0,atol=1e-8)


def test_known_identity_anomaly_is_preserved(data):
    d=reference_scenario(data,'athlete_1_extra_no_oct_3')
    residual=d.performance-d.fitness+d.fatigue
    assert sum(abs(residual)>1e-8)==1
    assert residual.iloc[-1]==pytest.approx(1,abs=1e-8)


