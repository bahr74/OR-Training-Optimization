"""Run Member 2's original schedule, FBSM and source-comparison experiments."""

from datetime import date
import importlib.metadata
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.baseline import solve_fbsm, traditional_training_load
from src.data_loader import (
    load_workbook_data,
    reference_scenario,
    source_hashes,
)
from src.model import athlete_parameters, simulate


TIME = np.arange(129, dtype=float)
INITIAL_STATE = {'fitness': 0.0, 'fatigue': 0.0, 'performance_offset': 0.0}
SETTINGS = {
    'method': 'exact',
    'control': 'left',
    'time_unit': 'day',
    'load_unit': 'percent',
    'state_unit': 'arbitrary',
}
OBJECTIVE_DEFINITION = 'terminal_fitness_minus_fatigue_minus_squared_load_integral'
FBSM_OPTIONS = {
    'initial_control': 50.0,
    'relaxation': 0.5,
    'tolerance': 1e-6,
    'max_iterations': 500,
}
OCT_SCENARIOS = [
    ('athlete_1_oct_lb0', 'athlete_1', 0.0003, 0.0, 100.0),
    ('athlete_1_oct_lb20', 'athlete_1', 0.0003, 20.0, 100.0),
    ('athlete_1_oct_lb40', 'athlete_1', 0.0003, 40.0, 100.0),
    ('athlete_2_oct_lb0', 'athlete_2', 0.0003, 0.0, 100.0),
    ('athlete_2_oct_lb20', 'athlete_2', 0.0003, 20.0, 100.0),
    ('athlete_2_oct_lb40', 'athlete_2', 0.0003, 40.0, 100.0),
    ('athlete_1_oct_a0p0001', 'athlete_1', 0.0001, 0.0, 100.0),
    ('athlete_1_oct_a0p001', 'athlete_1', 0.001, 0.0, 100.0),
]
PUBLISHED_TABLES = [
    ('athlete_1_traditional', 'Table 1', 598.0, 12390.0, 0.0483),
    ('athlete_1_oct_lb0', 'Table 1', 866.0, 8018.0, 0.1080),
    ('athlete_1_oct_lb20', 'Table 1', 778.0, 8362.0, 0.0930),
    ('athlete_1_oct_lb40', 'Table 1', 695.0, 9168.0, 0.0758),
    ('athlete_2_traditional', 'Table S1', 2012.0, 12390.0, 0.1624),
    ('athlete_2_oct_lb0', 'Table S1', 2080.0, 10300.0, 0.2019),
    ('athlete_2_oct_lb20', 'Table S1', 2045.0, 10400.0, 0.1966),
    ('athlete_2_oct_lb40', 'Table S1', 2013.0, 10654.0, 0.1889),
    ('athlete_1_oct_a0p0001', 'Table 2', 917.0, 10374.0, 0.0884),
    ('athlete_1_oct_a0p001', 'Table 2', 635.0, 4640.0, 0.1368),
]


def _performance_metrics(trajectory):
    """Return left-interval reporting metrics, separate from the OCT objective."""
    time = trajectory['time']
    load = trajectory['training_load'][:-1]
    intervals = np.diff(time)
    cumulative_load = float(np.dot(intervals, load))
    squared_integral = float(np.dot(intervals, load * load))
    terminal_performance = float(trajectory['performance'][-1])
    efficiency = terminal_performance / cumulative_load if cumulative_load > 0 else None
    return {
        'terminal_performance_au': terminal_performance,
        'cumulative_training_load_pct_day': cumulative_load,
        'squared_load_integral_pct2_day': squared_integral,
        'training_efficiency_au_per_pct_day': efficiency,
        'efficiency_status': 'defined' if efficiency is not None else 'undefined_zero_load',
    }


def _record_result(scenario_id, athlete_id, source_id, method, trajectory,
                   objective_value, converged, status, iterations, diagnostics,
                   penalty, lower, upper):
    metrics = _performance_metrics(trajectory)
    summary = {
        'scenario_id': scenario_id,
        'source_scenario_id': source_id,
        'athlete_id': athlete_id,
        'method': method,
        'A': penalty,
        'lower_bound_pct': lower,
        'upper_bound_pct': upper,
        'converged': converged,
        'status': status,
        'iterations': iterations,
        'objective_value_au': objective_value,
        **metrics,
    }
    curve = pd.DataFrame({
        'scenario_id': scenario_id,
        'source_scenario_id': source_id,
        'method': method,
        'time_days': trajectory['time'],
        'training_load_pct': trajectory['training_load'],
        'fitness_au': trajectory['fitness'],
        'fatigue_au': trajectory['fatigue'],
        'performance_au': trajectory['performance'],
    })
    convergence = {
        'scenario_id': scenario_id,
        'method': method,
        'converged': converged,
        'status': status,
        'iterations': iterations,
        'max_fixed_point_residual_pct': diagnostics.get('max_fixed_point_residual_pct'),
        'max_state_change_au': diagnostics.get('max_state_change_au'),
        'max_adjoint_change': diagnostics.get('max_adjoint_change'),
        'max_constraint_violation_pct': diagnostics.get('max_constraint_violation_pct'),
    }
    return summary, curve, convergence


def _paper_continuous_control(time, parameters, penalty, lower, upper, terminal_time):
    """Evaluate supplementary Eq. (S25) at explicit times for a fixed horizon.

    Evaluation points may be interval midpoints or a subset of the grid;
    their last value must never define the competition time.
    """
    time = np.asarray(time, dtype=float)
    raw = (
        parameters['k1'] * np.exp((time - terminal_time) / parameters['tau1'])
        - parameters['k2'] * np.exp((time - terminal_time) / parameters['tau2'])
    ) / (2 * penalty)
    return np.clip(raw, lower, upper)


def _discrete_analytical_control(time, parameters, penalty, lower, upper):
    """Closed-form control for the exact left-held finite-dimensional objective."""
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


def _source_comparisons(reference, trajectory, scenario_id, method):
    records = []
    interval_load = trajectory['training_load'][:-1]
    source_interval_load = reference['training_load_pct'].to_numpy()[1:]
    difference = interval_load - source_interval_load
    records.append({
        'scenario_id': scenario_id,
        'method': method,
        'source_scenario_id': reference['scenario_id'].iloc[0],
        'variable': 'training_load_pct',
        'source_available': True,
        'alignment': 'source rows for days 1..128 map to model intervals 0..127; day-zero placeholder excluded',
        'mae': float(np.mean(np.abs(difference))),
        'rmse': float(np.sqrt(np.mean(difference * difference))),
        'max_abs_error': float(np.max(np.abs(difference))),
        'terminal_error': float(difference[-1]),
    })
    for field in ('fitness', 'fatigue', 'performance'):
        values = reference[field].to_numpy()
        available = bool(np.all(np.isfinite(values)))
        if available:
            difference = trajectory[field] - values
            mae = float(np.mean(np.abs(difference)))
            rmse = float(np.sqrt(np.mean(difference * difference)))
            max_error = float(np.max(np.abs(difference)))
            terminal_error = float(difference[-1])
        else:
            mae = rmse = max_error = terminal_error = None
        records.append({
            'scenario_id': scenario_id,
            'method': method,
            'source_scenario_id': reference['scenario_id'].iloc[0],
            'variable': field,
            'source_available': available,
            'alignment': 'same reported time nodes',
            'mae': mae,
            'rmse': rmse,
            'max_abs_error': max_error,
            'terminal_error': terminal_error,
        })
    return records


def _plot_result(summary, trajectory, reference, output_path):
    time = trajectory['time']
    figure, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    axes[0, 0].step(time, trajectory['training_load'], where='post',
                    label=summary['method'], color='#1976b9')
    source_load = reference['training_load_pct'].to_numpy()
    axes[0, 0].step(reference['time_days'], source_load, where='pre',
                    label='Workbook daily series', color='black', alpha=0.7)
    axes[0, 0].set_ylabel('Training load (%)')

    for ax, field, label in (
            (axes[0, 1], 'fitness', 'Fitness (a.u.)'),
            (axes[1, 0], 'fatigue', 'Fatigue (a.u.)'),
            (axes[1, 1], 'performance', 'Performance (a.u.)')):
        if reference[field].notna().all():
            ax.plot(reference['time_days'], reference[field],
                    label='Workbook simulation', color='black', alpha=0.7)
        ax.plot(time, trajectory[field], label=summary['method'],
                color='#1976b9', linestyle='--')
        ax.set_ylabel(label)
        ax.set_xlabel('Time (days)')
        ax.grid(alpha=0.2)
        ax.legend(fontsize=8)
    axes[0, 0].set_xlabel('Time (days)')
    axes[0, 0].grid(alpha=0.2)
    axes[0, 0].legend(fontsize=8)
    figure.suptitle(
        f"{summary['scenario_id']} | simulated baseline vs publisher output")
    figure.savefig(output_path, dpi=150)
    plt.close(figure)


def _grid_refinement(athlete_id, lower):
    parameters = athlete_parameters(athlete_id)
    records = []
    for step in (1.0, 0.5, 0.25, 0.125):
        time = np.linspace(0.0, 128.0, int(128.0 / step) + 1)
        result = solve_fbsm(
            time,
            parameters,
            INITIAL_STATE,
            {'A': 0.0003, 'definition': OBJECTIVE_DEFINITION},
            {'lower': lower, 'upper': 100.0},
            SETTINGS,
            FBSM_OPTIONS,
        )
        if not result['converged']:
            raise RuntimeError(
                f'grid refinement failed to converge: {athlete_id}, '
                f'lower={lower}, step={step}')
        control = result['trajectory']['training_load'][:-1]
        midpoint = (time[:-1] + time[1:]) / 2
        continuous = _paper_continuous_control(
            midpoint, parameters, 0.0003, lower, 100.0, terminal_time=time[-1])
        metrics = _performance_metrics(result['trajectory'])
        records.append({
            'athlete_id': athlete_id,
            'lower_bound_pct': lower,
            'step_days': step,
            'n_intervals': len(control),
            'objective_value_au': result['objective_value'],
            'terminal_fitness_au': float(result['trajectory']['fitness'][-1]),
            'terminal_fatigue_au': float(result['trajectory']['fatigue'][-1]),
            'terminal_performance_au': metrics['terminal_performance_au'],
            'cumulative_training_load_pct_day': metrics[
                'cumulative_training_load_pct_day'],
            'control_rmse_vs_continuous_midpoint_pct': float(
                np.sqrt(np.mean((control - continuous) ** 2))),
            'control_max_error_vs_continuous_midpoint_pct': float(
                np.max(np.abs(control - continuous))),
            'iterations': result['iterations'],
            'max_fixed_point_residual_pct': result['diagnostics'][
                'max_fixed_point_residual_pct'],
            'converged': result['converged'],
        })
    return records


def main():
    root = Path.cwd()
    if not (root / 'references' / 'OR Final Project.pdf').is_file():
        raise RuntimeError('run this module from the repository root')
    fingerprints_before = source_hashes(root)
    data, _ = load_workbook_data(root / 'data' / 'raw' / 'Supplementary data.xlsx')
    tables_dir = root / 'results' / 'tables' / 'member_2'
    figures_dir = root / 'results' / 'figures' / 'member_2'
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    summaries = []
    curves = []
    convergence = []
    comparisons = []
    analytical = []

    for athlete_id, source_id in (
            ('athlete_1', 'athlete_1_traditional'),
            ('athlete_2', 'athlete_2_traditional')):
        parameters = athlete_parameters(athlete_id)
        load = traditional_training_load(TIME)
        trajectory = simulate(TIME, load, parameters, INITIAL_STATE, SETTINGS)
        summary, curve, diagnostic = _record_result(
            f'{athlete_id}_paper_traditional_schedule',
            athlete_id,
            source_id,
            'no_OCT_fixed_schedule',
            trajectory,
            None,
            None,
            'fixed_schedule_not_optimized',
            0,
            {},
            None,
            None,
            100.0,
        )
        summaries.append(summary)
        curves.append(curve)
        convergence.append(diagnostic)
        reference = reference_scenario(data, source_id)
        comparisons.extend(_source_comparisons(
            reference, trajectory, summary['scenario_id'], summary['method']))
        _plot_result(
            summary, trajectory, reference,
            figures_dir / f'{athlete_id}_traditional_schedule.png')

    for scenario_id, athlete_id, penalty, lower, upper in OCT_SCENARIOS:
        parameters = athlete_parameters(athlete_id)
        result = solve_fbsm(
            TIME,
            parameters,
            INITIAL_STATE,
            {'A': penalty, 'definition': OBJECTIVE_DEFINITION},
            {'lower': lower, 'upper': upper},
            SETTINGS,
            FBSM_OPTIONS,
        )
        if not result['converged']:
            raise RuntimeError(
                f'FBSM did not converge for {scenario_id}: {result["status"]}')
        trajectory = result['trajectory']
        summary, curve, diagnostic = _record_result(
            scenario_id, athlete_id, scenario_id, 'FBSM', trajectory,
            result['objective_value'], result['converged'], result['status'],
            result['iterations'], result['diagnostics'],
            penalty, lower, upper)
        summaries.append(summary)
        curves.append(curve)
        convergence.append(diagnostic)

        reference = reference_scenario(data, scenario_id)
        comparisons.extend(_source_comparisons(
            reference, trajectory, scenario_id, 'FBSM'))
        _plot_result(
            summary, trajectory, reference,
            figures_dir / f'{scenario_id}_fbsm.png')

        exact_control = _discrete_analytical_control(
            TIME, parameters, penalty, lower, upper)
        continuous_midpoint = _paper_continuous_control(
            (TIME[:-1] + TIME[1:]) / 2, parameters, penalty, lower, upper,
            terminal_time=TIME[-1])
        solved_control = trajectory['training_load'][:-1]
        for index, (start, end) in enumerate(zip(TIME[:-1], TIME[1:])):
            analytical.append({
                'scenario_id': scenario_id,
                'athlete_id': athlete_id,
                'A': penalty,
                'lower_bound_pct': lower,
                'upper_bound_pct': upper,
                'interval_start_day': start,
                'interval_end_day': end,
                'fbsm_interval_load_pct': solved_control[index],
                'exact_discrete_analytical_pct': exact_control[index],
                'continuous_S25_midpoint_pct': continuous_midpoint[index],
                'absolute_error_vs_discrete_pct': abs(
                    solved_control[index] - exact_control[index]),
                'absolute_difference_vs_continuous_midpoint_pct': abs(
                    solved_control[index] - continuous_midpoint[index]),
            })

    refinement = []
    for athlete_id in ('athlete_1', 'athlete_2'):
        for lower in (0.0, 20.0, 40.0):
            refinement.extend(_grid_refinement(athlete_id, lower))

    pd.DataFrame(summaries).to_csv(tables_dir / 'baseline_summary.csv', index=False)
    pd.concat(curves, ignore_index=True).to_csv(
        tables_dir / 'baseline_trajectories.csv', index=False)
    pd.DataFrame(convergence).to_csv(
        tables_dir / 'fbsm_convergence.csv', index=False)
    pd.DataFrame(comparisons).to_csv(
        tables_dir / 'source_comparison.csv', index=False)
    pd.DataFrame(analytical).to_csv(
        tables_dir / 'analytical_control_comparison.csv', index=False)
    pd.DataFrame(refinement).to_csv(
        tables_dir / 'grid_refinement.csv', index=False)
    summary_by_source_id = {
        row['source_scenario_id']: row for row in summaries
    }
    published_comparison = []
    for source_id, table, published_alpha, published_beta, published_efficiency in PUBLISHED_TABLES:
        result = summary_by_source_id[source_id]
        published_comparison.append({
            'source_scenario_id': source_id,
            'published_table': table,
            'published_terminal_performance_au': published_alpha,
            'reproduced_terminal_performance_au': result['terminal_performance_au'],
            'terminal_performance_difference_au': (
                result['terminal_performance_au'] - published_alpha),
            'published_cumulative_load_pct_day': published_beta,
            'reproduced_cumulative_load_pct_day': (
                result['cumulative_training_load_pct_day']),
            'cumulative_load_difference_pct_day': (
                result['cumulative_training_load_pct_day'] - published_beta),
            'published_efficiency_au_per_pct_day': published_efficiency,
            'reproduced_efficiency_au_per_pct_day': (
                result['training_efficiency_au_per_pct_day']),
            'efficiency_difference_au_per_pct_day': (
                result['training_efficiency_au_per_pct_day'] - published_efficiency),
            'reproduced_method': result['method'],
            'reproduced_status': result['status'],
        })
    pd.DataFrame(published_comparison).to_csv(
        tables_dir / 'published_table_comparison.csv', index=False)

    fingerprints_after = source_hashes(root)
    if fingerprints_before != fingerprints_after:
        raise RuntimeError('an original source file changed during the Member 2 run')
    packages = {}
    for name in ('numpy', 'scipy', 'pandas', 'matplotlib', 'openpyxl', 'pytest'):
        packages[name] = importlib.metadata.version(name)
    manifest = {
        'date': date.today().isoformat(),
        'scope': 'Member 2 no-OCT schedule and original FBSM only',
        'python': platform.python_version(),
        'platform': platform.platform(),
        'package_versions': packages,
        'primary_grid_days': '0..128 inclusive, 1-day step',
        'control_convention': 'left-held interval load; final node copies last interval',
        'model_settings': SETTINGS,
        'initial_state': INITIAL_STATE,
        'fbsm_options': FBSM_OPTIONS,
        'oct_scenarios': [
            {'scenario_id': scenario[0], 'athlete_id': scenario[1],
             'A': scenario[2], 'lower_bound_pct': scenario[3],
             'upper_bound_pct': scenario[4]}
            for scenario in OCT_SCENARIOS
        ],
        'grid_refinement_steps_days': [1.0, 0.5, 0.25, 0.125],
        'source_hashes_before_and_after_match': True,
        'source_hashes': fingerprints_after,
        'academic_approval': 'unconfirmed; exploratory technical work only',
    }
    (tables_dir / 'run_manifest.json').write_text(
        json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'Wrote Member 2 results to {tables_dir.relative_to(root)}')


if __name__ == '__main__':
    main()
