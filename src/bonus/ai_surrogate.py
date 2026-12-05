"""Synthetic optimizer surrogates, never physiological fatigue predictors."""

from copy import deepcopy
import hashlib
from pathlib import Path
from time import perf_counter
import warnings
import numpy as np
from scipy.special import expit
from scipy.optimize import linprog
from src.bonus.common import (default_configuration, build_problem, solve_nominal,
                              evaluate_schedule, feasible)

FEATURES = ['tau1', 'tau2', 'k1', 'k2', 'A', 'max_fatigue',
            'recovery_max_load', 'max_daily_load_change']
SEED = 20261204


def configuration_features(config):
    """Eight complete-scenario inputs; horizon, bounds and calendar are fixed."""
    if not np.array_equal(config['time'], np.arange(129, dtype=float)):
        raise ValueError('surrogate requires the daily 0..128 grid')
    if config['bounds'] != {'lower': 0., 'upper': 100.}:
        raise ValueError('surrogate requires 0..100 bounds')
    if any(config['initial_state'][k] != 0 for k in ['fitness','fatigue','performance_offset']):
        raise ValueError('surrogate requires zero original initial conditions')
    if config['constraints'].get('recovery_days') != list(range(7,129,7)):
        raise ValueError('surrogate requires recovery every seventh training day')
    build_problem(config)  # Validate all model/objective/constraint semantics.
    return np.array([config['parameters'][k] for k in FEATURES[:4]] +
                    [config['objective']['A']] + [config['constraints'][k] for k in FEATURES[5:]])


def synthetic_configurations(count, seed=SEED, out_of_distribution=False):
    """Latin-hypercube scenarios around both paper sets; all ranges hypothetical."""
    from scipy.stats import qmc
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError('count must be a positive integer')
    points = qmc.LatinHypercube(d=8, seed=seed).random(count)
    configs = []
    for i, point in enumerate(points):
        config = default_configuration('athlete_1' if i % 2 == 0 else 'athlete_2')
        pars = config['parameters']
        tau_width, gain_width = (.3,.2) if out_of_distribution else (.15,.1)
        for j, key in enumerate(FEATURES[:4]):
            width = tau_width if j < 2 else gain_width
            # OOD constants lie outside the training ranges relative to each base.
            factor = (1.25+.1*point[j]) if out_of_distribution else (1-width+2*width*point[j])
            pars[key] *= factor
        config['objective']['A'] = float(np.exp(np.log(.00015)+point[4]*np.log(4)))
        equilibrium = pars['k2']*pars['tau2']*100
        config['constraints'].update(max_fatigue=equilibrium*(.55+.4*point[5]),
                                     recovery_max_load=10+20*point[6],
                                     max_daily_load_change=15+25*point[7])
        configs.append(config)
    return configs


def generate_dataset(count=180, seed=SEED, out_of_distribution=False):
    """Keep complete, independently feasible SLSQP solutions as labels only."""
    features, targets, rows, accepted_configs, rejected = [], [], [], [], []
    start = perf_counter()
    for i, config in enumerate(synthetic_configurations(count, seed, out_of_distribution)):
        sample_id = f'{"ood" if out_of_distribution else "synthetic"}_{i:04d}'
        result = solve_nominal(config)
        row = {'sample_id': sample_id, 'base_athlete': f'athlete_{1+i%2}',
               'solver_status': result['status'], 'iterations': result['iterations'],
               'solver_runtime_seconds': result['diagnostics']['runtime_seconds']}
        if not result['converged'] or not feasible(result['metrics']):
            rejected.append(row)
            continue
        load = result['trajectory']['training_load'][:-1]
        # This second call is separate from the teacher's returned metrics.
        _, metrics = evaluate_schedule(config, load)
        if not feasible(metrics):
            row['solver_status'] = 'independent_verification_failed'
            rejected.append(row)
            continue
        row.update({'teacher_'+k: metrics[k] for k in ['objective_value','final_performance','max_fatigue',
                   'max_bound_violation','max_fatigue_violation','max_recovery_violation',
                   'max_daily_load_change_violation']})
        features.append(configuration_features(config)); targets.append(load.copy())
        rows.append(row); accepted_configs.append(config)
    return {'features': np.asarray(features).reshape(-1,8),
            'targets': np.asarray(targets).reshape(-1,128), 'metadata': rows,
            'configs': accepted_configs, 'rejected': rejected, 'attempted': count,
            'seed': seed, 'runtime_seconds': perf_counter()-start}


def split_scenarios(count, seed=SEED):
    """Split whole scenarios 70/15/remainder; never split days of one target."""
    if count < 7:
        raise ValueError('at least seven scenarios are needed for three splits')
    indices = np.random.default_rng(seed).permutation(count)
    a, b = int(round(.7*count)), int(round(.85*count))
    return {'train': indices[:a], 'validation': indices[a:b], 'test': indices[b:]}


def configuration_from_features(features):
    """Reconstruct the fixed experimental schema from one saved feature row."""
    values = np.asarray(features, float)
    if values.shape != (8,) or not np.all(np.isfinite(values)):
        raise ValueError('expected eight finite scenario features')
    config = default_configuration()
    config['parameters'] = dict(zip(FEATURES[:4], values[:4]))
    config['objective']['A'] = float(values[4])
    config['constraints'].update(dict(zip(FEATURES[5:], values[5:])))
    configuration_features(config)
    return config


def encode_targets(loads):
    """Finite logit targets; 0/100 labels use 0.01/99.99 only for encoding."""
    p = np.clip(np.asarray(loads)/100, 1e-4, 1-1e-4)
    return np.log(p/(1-p))/6


def decode_targets(scores):
    """Intrinsic bounded output link; raw model predictions are in [0,100]."""
    return 100*expit(6*np.asarray(scores))


def train_models(features, targets, splits, seed=SEED):
    """Fit preprocessing on train only; choose small models using validation only."""
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.compose import TransformedTargetRegressor
    from sklearn.linear_model import Ridge
    from sklearn.neural_network import MLPRegressor
    from threadpoolctl import threadpool_limits
    train, validation = splits['train'], splits['validation']
    candidates = [('ridge', {'alpha': alpha}, Ridge(alpha=alpha)) for alpha in [.1,1.,10.]]
    candidates += [('mlp', {'hidden_layer_sizes': [width]},
                    MLPRegressor(hidden_layer_sizes=(width,), solver='lbfgs',
                                 alpha=.01, max_iter=600, max_fun=15000,
                                 random_state=seed, tol=1e-6)) for width in [32,64]]
    best, records = {}, []
    with threadpool_limits(limits=1):
        for family, settings, regressor in candidates:
            model = TransformedTargetRegressor(regressor=make_pipeline(StandardScaler(),regressor),
                      func=encode_targets, inverse_func=decode_targets, check_inverse=False)
            start = perf_counter()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                model.fit(features[train], targets[train])
            prediction = model.predict(features[validation])
            error = float(np.mean(abs(prediction-targets[validation])))
            record = {'family': family, **settings, 'validation_mae_pp': error,
                      'fit_seconds': perf_counter()-start,
                      'warnings': [str(w.message) for w in caught]}
            records.append(record)
            if family not in best or error < best[family]['validation_mae_pp']:
                best[family] = {'model': model, 'validation_mae_pp': error, 'settings': settings}
    return {'models': {k:v['model'] for k,v in best.items()}, 'candidates': records,
            'selected': {k:{a:b for a,b in v.items() if a != 'model'} for k,v in best.items()},
            'feature_names': FEATURES, 'seed': seed,
            'training_min': np.min(features[train],axis=0),
            'training_max': np.max(features[train],axis=0),
            'output_semantics': 'raw bounded-link predictions; scheduling constraints require separate checking'}


def repair_schedule(config, prediction):
    """LP nearest schedule in L1 distance; explicit stage, not hidden clipping."""
    problem = build_problem(config)
    prediction = np.asarray(prediction, float)
    n = problem['n_variables']
    if prediction.shape != (n,) or not np.all(np.isfinite(prediction)):
        raise ValueError('prediction must have one finite load per interval')
    matrix, rhs = problem['constraint_matrix'], problem['constraint_upper']
    inequalities = np.vstack([np.c_[matrix,np.zeros((len(rhs),n))],
                               np.c_[np.eye(n),-np.eye(n)],
                               np.c_[-np.eye(n),-np.eye(n)]])
    result = linprog(np.r_[np.zeros(n),np.ones(n)], A_ub=inequalities,
                     b_ub=np.r_[rhs,prediction,-prediction],
                     bounds=list(zip(problem['lower_bounds'],problem['upper_bounds']))+[(0,None)]*n,
                     method='highs')
    if not result.success:
        raise ValueError('prediction repair problem is infeasible: '+result.message)
    load = np.clip(result.x[:n], 0, 100)  # Only remove LP roundoff at physical bounds.
    _, metrics = evaluate_schedule(config, load)
    if not feasible(metrics):
        raise ValueError('repaired prediction failed independent feasibility checking')
    return load


def evaluate_predictions(config, target, prediction):
    """Simulate the raw bounded-link model output before any LP repair."""
    _, metrics = evaluate_schedule(config, prediction)
    _, reference = evaluate_schedule(config, target)
    result = {k: metrics[k] for k in ['objective_value','final_performance','max_fatigue',
              'max_bound_violation','max_fatigue_violation','max_recovery_violation',
              'max_daily_load_change_violation']}
    result.update(load_mae_pp=float(np.mean(abs(prediction-target))),
                  load_rmse_pp=float(np.sqrt(np.mean((prediction-target)**2))),
                  performance_error=metrics['final_performance']-reference['final_performance'],
                  peak_fatigue_error=metrics['max_fatigue']-reference['max_fatigue'],
                  objective_gap=reference['objective_value']-metrics['objective_value'],
                  feasible=feasible(metrics))
    return result


def save_bundle(bundle, path):
    """Serialize only our locally trained bundle; return its integrity digest."""
    import joblib
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    joblib.dump(bundle,path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_bundle(path, expected_sha256):
    """Verify our trusted local artifact before joblib loading; never load uploads.

    A checksum detects accidental alteration, not malicious pickle contents.
    Both the model and its expected digest must come from trusted local work.
    """
    import joblib
    path = Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_sha256:
        raise ValueError('local model fingerprint mismatch')
    return joblib.load(path)
