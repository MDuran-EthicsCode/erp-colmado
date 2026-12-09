from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.main import app

BASE = '/api/product'


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_product_crud_roundtrip(client):
    created_id = None
    try:
        response = client.post(
            BASE,
            json={'product_name': '  Rice 5lb  ', 'stock': 12, 'price': '150.2500'},
        )
        assert response.status_code == 201, response.text
        body = response.json()
        created_id = body['id']
        assert isinstance(created_id, int)
        assert body['product_name'] == 'Rice 5lb'
        assert body['stock'] == 12
        assert Decimal(str(body['price'])) == Decimal('150.25')

        response = client.get(f'{BASE}/{created_id}')
        assert response.status_code == 200
        assert response.json()['id'] == created_id
        assert response.json()['product_name'] == 'Rice 5lb'

        response = client.get(BASE)
        assert response.status_code == 200
        assert any(item['id'] == created_id for item in response.json())

        response = client.put(
            f'{BASE}/{created_id}',
            json={'product_name': 'Beans', 'stock': 3, 'price': '99.9999'},
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert body['id'] == created_id
        assert body['product_name'] == 'Beans'
        assert body['stock'] == 3
        assert Decimal(str(body['price'])) == Decimal('99.9999')

        response = client.delete(f'{BASE}/{created_id}')
        assert response.status_code == 204
        assert response.content == b''

        response = client.get(f'{BASE}/{created_id}')
        assert response.status_code == 404
        created_id = None
    finally:
        if created_id is not None:
            client.delete(f'{BASE}/{created_id}')


def test_missing_record_returns_404(client):
    missing_id = 2147483000
    assert client.get(f'{BASE}/{missing_id}').status_code == 404
    assert client.put(
        f'{BASE}/{missing_id}',
        json={'product_name': 'X', 'stock': 1, 'price': '1.00'},
    ).status_code == 404
    assert client.delete(f'{BASE}/{missing_id}').status_code == 404


@pytest.mark.parametrize(
    'payload',
    [
        {'stock': 1, 'price': '1.00'},
        {'product_name': '   ', 'stock': 1, 'price': '1.00'},
        {'product_name': 'a' * 256, 'stock': 1, 'price': '1.00'},
        {'product_name': 'Milk', 'stock': None, 'price': '1.00'},
        {'product_name': 'Milk', 'stock': 1, 'price': None},
        {'product_name': 'Milk', 'stock': 1, 'price': '1.12345'},
        {'product_name': 'Milk', 'stock': 1, 'price': '12345678901234567.0'},
        {'product_name': 'Milk', 'stock': 1, 'price': '1.00', 'extra': 'nope'},
    ],
)
def test_invalid_payloads_are_rejected(client, payload):
    response = client.post(BASE, json=payload)
    assert response.status_code == 422


def test_update_requires_full_payload(client):
    created_id = None
    try:
        response = client.post(
            BASE,
            json={'product_name': 'Sugar', 'stock': 5, 'price': '45.5'},
        )
        assert response.status_code == 201
        created_id = response.json()['id']
        response = client.put(f'{BASE}/{created_id}', json={'stock': 7})
        assert response.status_code == 422
    finally:
        if created_id is not None:
            assert client.delete(f'{BASE}/{created_id}').status_code == 204
