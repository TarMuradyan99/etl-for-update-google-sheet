from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import Any, Dict
from urllib.parse import quote_plus

import pandas as pd
import yaml
from dotenv import load_dotenv

from extract import load_api_data, load_files, load_sql_data
from export_excel import export_excel
from export_sheets import export_google_sheets
from transform import transform
from validate import validate


def _load_config(path: str) -> dict:
    with open(path, 'r', encoding='utf-8') as handle:
        return yaml.safe_load(handle) or {}


def _load_optional_yaml(path: str) -> Dict[str, Any]:
    if not path or not os.path.isfile(path):
        return {}
    with open(path, 'r', encoding='utf-8') as handle:
        return yaml.safe_load(handle) or {}


def _setup_logging(log_path: str) -> None:
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
    )


def _build_sql_uri_from_env() -> str:
    explicit = os.getenv('SQL_URI')
    if explicit:
        return explicit

    host = os.getenv('SQL_HOST')
    port = os.getenv('SQL_PORT')
    database = os.getenv('SQL_DATABASE')
    user = os.getenv('SQL_USER')
    password = os.getenv('SQL_PASSWORD')
    driver = os.getenv('SQL_DRIVER', 'postgresql+psycopg2')

    if not all([host, port, database, user, password]):
        return ''

    safe_password = quote_plus(password)
    return f'{driver}://{user}:{safe_password}@{host}:{port}/{database}'


def _merge_sources(frames: list[pd.DataFrame]) -> pd.DataFrame:
    frames = [frame for frame in frames if not frame.empty]
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True, sort=False)


def _prepare_api_headers() -> Dict[str, str]:
    headers: Dict[str, str] = {}
    api_key = os.getenv('API_KEY')
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    return headers


def main() -> None:
    load_dotenv()
    config = _load_config(os.path.join('config', 'settings.yaml'))
    _setup_logging(config.get('log_file', os.path.join('logs', 'pipeline.log')))

    input_dir = config.get('input_dir', os.path.join('data', 'raw'))
    processed_dir = config.get('processed_dir', os.path.join('data', 'processed'))
    output_dir = config.get('output_dir', os.path.join('data', 'output'))

    sql_config = _load_optional_yaml(config.get('sql_queries_file', ''))
    api_config = _load_optional_yaml(config.get('api_endpoints_file', ''))

    sql_uri = _build_sql_uri_from_env()
    api_base_url = os.getenv('API_BASE_URL', '')

    sql_df, sql_sources = load_sql_data(sql_config.get('queries', []), sql_uri)
    api_df, api_sources = load_api_data(api_config.get('endpoints', []), api_base_url, _prepare_api_headers())
    file_df, file_sources = load_files(input_dir)

    logging.info('Loaded SQL sources: %s', len(sql_sources))
    logging.info('Loaded API sources: %s', len(api_sources))
    logging.info('Loaded file sources: %s', len(file_sources))

    raw_df = _merge_sources([sql_df, api_df, file_df])
    if raw_df.empty:
        logging.warning('No input data found from SQL, API, or files.')
        return

    cleaned_df = transform(raw_df, config)
    report = validate(cleaned_df, config)

    os.makedirs(processed_dir, exist_ok=True)
    processed_path = os.path.join(processed_dir, 'processed.csv')
    cleaned_df.to_csv(processed_path, index=False)

    if config.get('output_excel', False):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_name = config.get('output_excel_name', f'report_{timestamp}.xlsx')
        export_excel(cleaned_df, report, output_dir, excel_name)

    if config.get('output_google_sheets', True):
        sheet_id = os.getenv('GOOGLE_SHEET_ID', '')
        service_account_file = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', '')
        if sheet_id and service_account_file:
            export_google_sheets(cleaned_df, report, sheet_id, service_account_file)
        else:
            logging.warning('Google Sheets credentials missing; skipping sheet export.')

    logging.info('Pipeline completed successfully')


if __name__ == '__main__':
    main()
