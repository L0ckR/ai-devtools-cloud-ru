import uuid
import os
from typing import Dict, Any

import pytest


pytestmark = pytest.mark.skipif(
    not os.getenv("RUN_LIVE_COMPUTE_TESTS"),
    reason="Live Evolution Compute API is not available in CI",
)


RESOURCE_MATRIX = [
    {
        'name': 'vm',
        'endpoint': '/v1/vms',
        'payload': {
            'name': 'qa-autotest-vm',
            'flavor_id': 'replace-with-flavor-id',
            'image_id': 'replace-with-image-id',
            'disk_size_gb': 20,
        },
        'update': {'name': 'qa-autotest-vm-updated'},
    },
    {
        'name': 'disk',
        'endpoint': '/v1/disks',
        'payload': {
            'name': 'qa-autotest-disk',
            'size_gb': 50,
            'type': 'network-ssd',
        },
        'update': {'size_gb': 100},
    },
    {
        'name': 'flavor',
        'endpoint': '/v1/flavors',
        'payload': {
            'name': 'qa-autotest-flavor',
            'vcpus': 4,
            'ram_mb': 8192,
        },
        'update': {'ram_mb': 12288},
    },
]


@pytest.mark.parametrize('resource', RESOURCE_MATRIX, ids=[r['name'] for r in RESOURCE_MATRIX])
def test_crud_resource(httpx_client, api_settings: Dict[str, Any], resource: Dict[str, Any]):
    """
    Template for CRUD lifecycle using the public Evolution Compute API.
    Replace payload identifiers with values valid for the target environment.
    """

    # Create
    create_payload = {**resource['payload'], 'client_request_id': str(uuid.uuid4())}
    create_resp = httpx_client.post(resource['endpoint'], json=create_payload)
    assert create_resp.status_code in {200, 201, 202}, create_resp.text
    created = create_resp.json()
    resource_id = created.get('id') or created.get('data', {}).get('id')
    assert resource_id, f"Cannot find id in create response: {created}"

    # Read
    get_resp = httpx_client.get(f"{resource['endpoint']}/{resource_id}")
    assert get_resp.status_code == 200, get_resp.text
    details = get_resp.json()
    assert details, 'Empty body on GET response'

    # Update
    update_resp = httpx_client.patch(f"{resource['endpoint']}/{resource_id}", json=resource['update'])
    assert update_resp.status_code in {200, 202}, update_resp.text

    # List for presence
    list_resp = httpx_client.get(resource['endpoint'], params={'project_id': api_settings['project_id']})
    assert list_resp.status_code == 200, list_resp.text
    listing = list_resp.json()
    assert str(resource_id) in str(listing), 'Created resource not present in listing'

    # Delete
    delete_resp = httpx_client.delete(f"{resource['endpoint']}/{resource_id}")
    assert delete_resp.status_code in {200, 202, 204}, delete_resp.text
