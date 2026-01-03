from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import gspread
from google.oauth2.service_account import Credentials


def _summary_table(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    numeric = df.select_dtypes(include='number')
    if numeric.empty:
        return pd.DataFrame({'row_count': [len(df)]})
    summary = numeric.agg(['count', 'sum', 'mean']).transpose().reset_index()
    summary = summary.rename(columns={'index': 'metric'})
    return summary


def _validation_frame(report: Dict[str, Any]) -> pd.DataFrame:
    base = {
        'passed': report.get('passed'),
        'row_count': report.get('row_count'),
        'missing_columns': ','.join(report.get('missing_columns', [])),
    }
    validation_df = pd.DataFrame([base])
    null_counts = report.get('null_counts', {})
    if not null_counts:
        return validation_df

    null_counts_df = pd.DataFrame(list(null_counts.items()), columns=['column', 'null_count'])
    spacer = pd.DataFrame([{}])
    return pd.concat([validation_df, spacer, null_counts_df], ignore_index=True)


def _get_client(service_account_file: str) -> gspread.Client:
    scopes = ['https://www.googleapis.com/auth/spreadsheets']
    creds = Credentials.from_service_account_file(service_account_file, scopes=scopes)
    return gspread.authorize(creds)


def _write_frame(worksheet: gspread.Worksheet, df: pd.DataFrame) -> None:
    if df.empty:
        values = [df.columns.tolist()] if len(df.columns) else []
    else:
        values = [df.columns.tolist()] + df.fillna('').astype(str).values.tolist()

    worksheet.clear()
    if values:
        worksheet.update('A1', values)


def export_google_sheets(
    df: pd.DataFrame,
    report: Dict[str, Any],
    spreadsheet_id: str,
    service_account_file: str,
) -> None:
    client = _get_client(service_account_file)
    sheet = client.open_by_key(spreadsheet_id)

    tabs = {
        'Merged_Data': df,
        'Summary': _summary_table(df),
        'Validation_Report': _validation_frame(report),
        'Metadata': pd.DataFrame([
            {'key': 'rows', 'value': len(df)},
            {'key': 'missing_columns', 'value': ','.join(report.get('missing_columns', []))},
        ]),
    }

    for name, frame in tabs.items():
        try:
            worksheet = sheet.worksheet(name)
        except gspread.WorksheetNotFound:
            worksheet = sheet.add_worksheet(title=name, rows=1000, cols=26)
        _write_frame(worksheet, frame)
