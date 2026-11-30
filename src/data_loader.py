"""Read immutable publisher simulations, retaining sheet/row/cell provenance."""

from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
import openpyxl


def scenario_catalog():
    """Return 21 stable scenario records with source settings, not fitted values."""
    records = []
    for n in range(1, 22):
        athlete = 'athlete_2' if 13 <= n <= 16 else 'athlete_1'
        method, lower, penalty, figure, table = 'published_oct', 0, .0003, None, None
        if n == 1:
            suffix, method, lower, penalty, figure, table = 'traditional', 'traditional', None, None, '1', '1'
        elif 2 <= n <= 4:
            lower = [0,20,40][n-2]; suffix = f'oct_lb{lower}'; figure,table = str(n),'1'
        elif 5 <= n <= 9:
            penalty = [1,.1,.01,.0001,.001][n-5]
            suffix = ['oct_a1','oct_a0p1','oct_a0p01','oct_a0p0001_load','oct_a0p001_load'][n-5]
            figure = str(n)
        elif n in (10,11):
            penalty = .0001 if n == 10 else .001
            suffix = 'oct_a0p0001' if n == 10 else 'oct_a0p001'; table = '2'
        elif n == 12:
            suffix, method, lower, penalty, table = 'traditional_table2','traditional',None,None,'2'
        elif n == 13:
            suffix, method, lower, penalty, figure,table = 'traditional','traditional',None,None,'S1','S1'
        elif 14 <= n <= 16:
            lower = [0,20,40][n-14];suffix=f'oct_lb{lower}';figure,table=f'S{n-12}','S1'
        elif n == 17:
            suffix,table='oct_lb0_table_s2','S2'
        else:
            suffix,method,lower,penalty,figure,table=f'extra_no_oct_{n-17}','no_oct',None,None,f'S{n-13}','S2'
        records.append({'scenario_id':f'{athlete}_{suffix}','source_sheet':f'Sheet {n}',
                        'athlete_id':athlete,'source_method':method,'A':penalty,
                        'lower_bound_pct':lower,'upper_bound_pct':100,
                        'figure':figure,'table':table})
    return records


def source_hashes(root):
    """SHA-256 files in references and data/raw, keyed by repository path."""
    root = Path(root)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for directory in ('references', 'data/raw') for p in sorted((root/directory).iterdir())
            if p.is_file()}


def load_workbook_data(workbook_path):
    """Return normalized DataFrame and catalog; unavailable states stay NaN.

    Numeric-time rows are observations. Unexpected schemas, nonnumeric nonblank
    cells, formulas and absent sheets raise errors. Source values are not clipped.
    """
    path = Path(workbook_path)
    book = openpyxl.load_workbook(path, data_only=False, read_only=True)
    rows = []
    try:
        catalog = scenario_catalog()
        if book.sheetnames != [r['source_sheet'] for r in catalog]:
            raise ValueError('expected the 21 publisher sheets in original order')
        for record in catalog:
            sheet = book[record['source_sheet']]
            header_cells = next(sheet.iter_rows(min_row=3,max_row=3,max_col=5))
            headers = [c.value for c in header_cells]
            expected = ['time_days', 'performance', 'fitness', 'fatigue', 'training_load_pct']
            n = int(sheet.title.split()[-1])
            if 5 <= n <= 9:
                expected = ['time_days','training_load_pct']
            elif 10 <= n <= 12:
                expected = ['time_days','performance','training_load_pct']
            record['source_description'] = sheet.cell(1,1).value
            record['source_headers'] = dict(zip(expected,headers[:len(expected)]))
            record['units'] = {'time_days':'day','training_load_pct':'percent (0-100)',
                               'fitness':'arbitrary','fatigue':'arbitrary','performance':'arbitrary'}
            for c,name in enumerate(expected):
                prefix={'time_days':'Time','training_load_pct':'Training load',
                        'performance':'Performance','fitness':'Fitness','fatigue':'Fatigue'}[name]
                if not isinstance(headers[c],str) or not headers[c].startswith(prefix):
                    raise ValueError(f'unexpected header: {sheet.title} column {c+1}')
            for index,cells in enumerate(sheet.iter_rows(min_row=4,max_col=len(expected)),4):
                values = [c.value for c in cells]
                if all(v is None for v in values):
                    continue
                if not isinstance(values[0],(int,float)) or isinstance(values[0],bool):
                    raise ValueError(f'invalid time: {sheet.title}!A{index}')
                row = {key:np.nan for key in ('performance','fitness','fatigue','training_load_pct')}
                for name,cell in zip(expected,cells):
                    value=cell.value
                    if cell.data_type == 'f':
                        raise ValueError('source formulas require explicit recalculation; cached values not accepted')
                    if value is not None and (not isinstance(value,(int,float)) or isinstance(value,bool) or not np.isfinite(value)):
                        raise ValueError(f'invalid numeric cell: {sheet.title} row {index}')
                    row[name]=np.nan if value is None else float(value)
                row.update({'scenario_id':record['scenario_id'],'athlete_id':record['athlete_id'],
                            'source_method':record['source_method'],'source_workbook':path.name,
                            'source_sheet':sheet.title,'source_row':index,
                            'source_cells':f'A{index}:{openpyxl.utils.get_column_letter(len(expected))}{index}'})
                rows.append(row)
        return pd.DataFrame(rows), catalog
    finally:
        book.close()


def reference_scenario(data, scenario_id):
    """Select a scenario in source-row order without filling unavailable states."""
    result = data.loc[data.scenario_id == scenario_id].copy()
    if result.empty:
        raise ValueError(f'unknown scenario_id: {scenario_id}')
    return result.sort_values('source_row').reset_index(drop=True)


def export_processed(data, catalog, output_directory):
    """Write CSV derivatives and metadata to an explicit processed path."""
    import json
    output = Path(output_directory)
    directory_parts = {part.casefold() for part in output.resolve().parts}
    if directory_parts.intersection({'raw', 'references'}):
        raise ValueError('output_directory must not be an original-source directory')
    output.mkdir(parents=True,exist_ok=True)
    data.to_csv(output/'reference_trajectories.csv',index=False,float_format='%.17g')
    (output/'scenario_catalog.json').write_text(json.dumps(catalog,indent=2),encoding='utf-8')
