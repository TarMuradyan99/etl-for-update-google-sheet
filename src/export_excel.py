from __future__ import annotations

import os
from typing import Any, Dict

import pandas as pd


def _summary_table(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    numeric = df.select_dtypes(include='number')
    if numeric.empty:
        return pd.DataFrame({'row_count': [len(df)]})
    summary = numeric.agg(['count', 'sum', 'mean']).transpose().reset_index()
    summary = summary.rename(columns={'index': 'metric'})
    return summary


def export_excel(df: pd.DataFrame, report: Dict[str, Any], output_dir: str, filename: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)

    validation_df = pd.DataFrame([
        {
            'passed': report.get('passed'),
            'row_count': report.get('row_count'),
            'missing_columns': ','.join(report.get('missing_columns', [])),
        }
    ])

    null_counts = report.get('null_counts', {})
    if null_counts:
        null_counts_df = pd.DataFrame(list(null_counts.items()), columns=['column', 'null_count'])
    else:
        null_counts_df = pd.DataFrame(columns=['column', 'null_count'])

    metadata = pd.DataFrame([
        {'key': 'output_file', 'value': filename},
        {'key': 'rows', 'value': len(df)},
    ])

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Clean_Data')
        _summary_table(df).to_excel(writer, index=False, sheet_name='Summary')
        validation_df.to_excel(writer, index=False, sheet_name='Validation_Report')
        null_counts_df.to_excel(writer, index=False, sheet_name='Validation_Report', startrow=len(validation_df) + 2)
        metadata.to_excel(writer, index=False, sheet_name='Metadata')

    return output_path
