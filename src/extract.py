import os
from typing import Any, Dict, List, Tuple
from urllib.parse import urljoin

import pandas as pd
import requests
from sqlalchemy import create_engine


def _read_csv(path: str) -> pd.DataFrame:
    try:
        return pd.read_csv(path)
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding='latin1')


def load_files(input_dir: str, allowed_ext: Tuple[str, ...] = ('.csv', '.xlsx', '.xls')) -> Tuple[pd.DataFrame, List[str]]:
    frames: List[pd.DataFrame] = []
    sources: List[str] = []

    if not os.path.isdir(input_dir):
        return pd.DataFrame(), sources

    for name in os.listdir(input_dir):
        path = os.path.join(input_dir, name)
        if not os.path.isfile(path):
            continue
        _, ext = os.path.splitext(name)
        if ext.lower() not in allowed_ext:
            continue

        if ext.lower() == '.csv':
            df = _read_csv(path)
        else:
            df = pd.read_excel(path)

        df['source_type'] = 'file'
        df['source_name'] = name
        frames.append(df)
        sources.append(name)

    if not frames:
        return pd.DataFrame(), sources

    combined = pd.concat(frames, ignore_index=True)
    return combined, sources


def load_sql_data(queries: List[Dict[str, Any]], sql_uri: str) -> Tuple[pd.DataFrame, List[str]]:
    frames: List[pd.DataFrame] = []
    sources: List[str] = []

    if not sql_uri or not queries:
        return pd.DataFrame(), sources

    engine = create_engine(sql_uri)
    try:
        for item in queries:
            name = item.get('name', 'query')
            query = item.get('query')
            if not query:
                continue
            df = pd.read_sql_query(query, engine)
            df['source_type'] = 'sql'
            df['source_name'] = name
            frames.append(df)
            sources.append(name)
    finally:
        engine.dispose()

    if not frames:
        return pd.DataFrame(), sources

    combined = pd.concat(frames, ignore_index=True)
    return combined, sources


def _normalize_api_payload(payload: Any) -> List[Dict[str, Any]]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ('data', 'results', 'items'):
            value = payload.get(key)
            if isinstance(value, list):
                return value
        return [payload]
    return []


def _resolve_url(endpoint: Dict[str, Any], base_url: str) -> str:
    url = endpoint.get('url')
    if url:
        return url
    path = endpoint.get('path', '')
    if base_url and path:
        return urljoin(base_url.rstrip('/') + '/', path.lstrip('/'))
    return ''


def load_api_data(endpoints: List[Dict[str, Any]], base_url: str, headers: Dict[str, str]) -> Tuple[pd.DataFrame, List[str]]:
    frames: List[pd.DataFrame] = []
    sources: List[str] = []

    if not endpoints:
        return pd.DataFrame(), sources

    for endpoint in endpoints:
        name = endpoint.get('name', 'endpoint')
        url = _resolve_url(endpoint, base_url)
        if not url:
            continue

        params = endpoint.get('params') or {}
        response = requests.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        payload = response.json()
        rows = _normalize_api_payload(payload)
        df = pd.DataFrame(rows)
        df['source_type'] = 'api'
        df['source_name'] = name
        frames.append(df)
        sources.append(name)

    if not frames:
        return pd.DataFrame(), sources

    combined = pd.concat(frames, ignore_index=True)
    return combined, sources
