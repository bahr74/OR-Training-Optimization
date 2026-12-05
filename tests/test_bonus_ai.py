"""Whole-scenario synthetic data, leakage prevention and trusted local inference."""
import numpy as np
import pytest
import pandas as pd
from src.bonus.ai_surrogate import (generate_dataset,split_scenarios,train_models,save_bundle,
    load_bundle,configuration_features,configuration_from_features,repair_schedule,evaluate_predictions)


@pytest.fixture(scope='module')
def small_dataset():
    return generate_dataset(12,seed=123)


def test_dataset_shapes_valid_labels_and_reproducible_generation(small_dataset):
    data=small_dataset;again=generate_dataset(12,seed=123)
    assert data['features'].shape==(12,8) and data['targets'].shape==(12,128)
    assert not data['rejected']
    np.testing.assert_array_equal(data['features'],again['features'])
    np.testing.assert_allclose(data['targets'],again['targets'],atol=1e-8)
    np.testing.assert_allclose(configuration_features(configuration_from_features(data['features'][0])),data['features'][0])


def test_splits_are_reproducible_disjoint_complete_scenarios():
    split=split_scenarios(180,99);again=split_scenarios(180,99)
    assert [len(v) for v in split.values()]==[126,27,27]
    for key in split:np.testing.assert_array_equal(split[key],again[key])
    assert len(set(np.concatenate(list(split.values()))))==180
    assert not set(split['train'])&set(split['test'])


def test_saved_features_use_input_ceiling_not_teacher_peak(small_dataset,tmp_path):
    from scripts.train_surrogate import dataset_frame
    from src.bonus.ai_surrogate import FEATURES
    frame=dataset_frame(small_dataset)
    assert frame.columns.is_unique and 'teacher_max_fatigue' in frame.columns
    path=tmp_path/'scenarios.csv';frame.to_csv(path,index=False,float_format='%.17g')
    restored=pd.read_csv(path)
    np.testing.assert_allclose(restored[FEATURES].to_numpy(),small_dataset['features'],rtol=1e-12)
    np.testing.assert_allclose(restored.max_fatigue,small_dataset['features'][:,5],rtol=1e-12)


def test_model_training_scaling_serialization_and_raw_feasibility(small_dataset,tmp_path):
    data=small_dataset;split=split_scenarios(12,123)
    bundle=train_models(data['features'],data['targets'],split,123)
    model=bundle['models']['mlp']
    scaler=model.regressor_.steps[0][1]
    np.testing.assert_allclose(scaler.mean_,data['features'][split['train']].mean(axis=0))
    prediction=model.predict(data['features'][split['test']])[0]
    assert prediction.shape==(128,) and np.all((prediction>=0)&(prediction<=100))
    i=int(split['test'][0]);raw=evaluate_predictions(data['configs'][i],data['targets'][i],prediction)
    assert raw['load_rmse_pp']>=0 and isinstance(raw['feasible'],bool)
    repaired=repair_schedule(data['configs'][i],prediction)
    assert evaluate_predictions(data['configs'][i],data['targets'][i],repaired)['feasible']
    path=tmp_path/'local.joblib';digest=save_bundle(bundle,path)
    loaded=load_bundle(path,digest)
    np.testing.assert_array_equal(model.predict(data['features'][:1]),loaded['models']['mlp'].predict(data['features'][:1]))
    with pytest.raises(ValueError):load_bundle(path,'not-the-recorded-hash')


def test_raw_predictions_do_not_receive_hidden_constraint_repairs(small_dataset):
    config=small_dataset['configs'][0]
    raw=np.full(128,100.)
    metrics=evaluate_predictions(config,small_dataset['targets'][0],raw)
    assert not metrics['feasible'] and metrics['max_recovery_violation']>0
    assert np.all(raw==100.)
