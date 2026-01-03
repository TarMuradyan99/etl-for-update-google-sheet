from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(' ', '_', regex=False)
    )
    return df


def _apply_calculated_fields(df: pd.DataFrame, rules: List[Dict[str, Any]]) -> pd.DataFrame:
    if not rules:
        return df

    df = df.copy()
    for rule in rules:
        name = rule.get('name')
        op = rule.get('operation')
        cols = rule.get('columns', [])
        if not name or not op or len(cols) < 2:
            continue
        if not all(c in df.columns for c in cols):
            continue

        if op == 'sum':
            df[name] = df[cols].sum(axis=1, numeric_only=True)
        elif op == 'diff':
            df[name] = df[cols[0]] - df[cols[1]]
    return df


def transform(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    if df.empty:
        return df

    df = _normalize_columns(df)

    drop_columns = config.get('drop_columns', [])
    if drop_columns:
        df = df.drop(columns=[c for c in drop_columns if c in df.columns])

    rename_columns = config.get('rename_columns', {})
    if rename_columns:
        df = df.rename(columns=rename_columns)

    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].astype(str).str.strip()

    fillna = config.get('fillna', {})
    for col, value in fillna.items():
        if col in df.columns:
            df[col] = df[col].fillna(value)

    df = _apply_calculated_fields(df, config.get('calculated_fields', []))
    df = df.drop_duplicates()
    return df
