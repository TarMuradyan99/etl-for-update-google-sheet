from __future__ import annotations

from typing import Any, Dict

import pandas as pd


def validate(df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
    required = config.get('required_columns', [])
    missing = [c for c in required if c not in df.columns]

    null_counts = {}
    for col in required:
        if col in df.columns:
            null_counts[col] = int(df[col].isna().sum())

    report = {
        'passed': len(missing) == 0,
        'missing_columns': missing,
        'null_counts': null_counts,
        'row_count': int(len(df)),
    }
    return report
