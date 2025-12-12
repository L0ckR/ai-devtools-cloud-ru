import json
import os
from pathlib import Path
from typing import Dict, Any, Iterator

import httpx
import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        '--env-file',
        action='store',
        default='config/env.example.json',
        help='Path to JSON file with ui/api configuration',
    )


def load_env_config(path: str) -> Dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f'Config file not found: {config_path}')

    return json.loads(config_path.read_text())


@pytest.fixture(scope='session')
def env_config(pytestconfig: pytest.Config) -> Dict[str, Any]:
    return load_env_config(pytestconfig.getoption('env_file'))


@pytest.fixture(scope='session')
def api_settings(env_config: Dict[str, Any]) -> Dict[str, Any]:
    api_cfg = env_config.get('api', {})
    base_url = os.getenv('COMPUTE_API_BASE_URL', api_cfg.get('base_url', 'https://compute.api.cloud.ru'))
    token = os.getenv('USERPLANE_API_TOKEN', api_cfg.get('token'))

    if not token:
        raise RuntimeError('USERPLANE_API_TOKEN is required for compute API tests')

    return {
        'base_url': base_url,
        'token': token,
        'project_id': api_cfg.get('project_id', 'demo-project'),
        'timeouts': api_cfg.get('timeouts', {'request': 30.0, 'operation': 120.0}),
    }


@pytest.fixture(scope='session')
def auth_headers(api_settings: Dict[str, Any]) -> Dict[str, str]:
    return {'Authorization': f"Bearer {api_settings['token']}"}


@pytest.fixture()
def httpx_client(api_settings: Dict[str, Any], auth_headers: Dict[str, str]) -> Iterator[httpx.Client]:
    timeout = api_settings['timeouts'].get('request', 30.0)
    with httpx.Client(base_url=api_settings['base_url'], headers=auth_headers, timeout=timeout) as client:
        yield client
