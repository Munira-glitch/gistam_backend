import pytest
from httpx import AsyncClient


BASE = "/api/v1/auth"

VALID_USER = {
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "display_name": "Test User"
}


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    response = await client.post(f"{BASE}/register", json=VALID_USER)
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["username"] == "testuser"
    assert data["user"]["email"] == "test@example.com"
    assert "access_token" in data["tokens"]
    assert "refresh_token" in data["tokens"]
    assert "password_hash" not in data["user"]


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    await client.post(f"{BASE}/register", json=VALID_USER)
    response = await client.post(f"{BASE}/register", json=VALID_USER)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_invalid_username(client: AsyncClient):
    response = await client.post(f"{BASE}/register", json={
        **VALID_USER,
        "username": "ab",  # too short
        "email": "other@example.com"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_with_email(client: AsyncClient):
    await client.post(f"{BASE}/register", json=VALID_USER)
    response = await client.post(f"{BASE}/login", json={
        "identifier": VALID_USER["email"],
        "password": VALID_USER["password"]
    })
    assert response.status_code == 200
    assert "access_token" in response.json()["tokens"]


@pytest.mark.asyncio
async def test_login_with_username(client: AsyncClient):
    await client.post(f"{BASE}/register", json=VALID_USER)
    response = await client.post(f"{BASE}/login", json={
        "identifier": VALID_USER["username"],
        "password": VALID_USER["password"]
    })
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    await client.post(f"{BASE}/register", json=VALID_USER)
    response = await client.post(f"{BASE}/login", json={
        "identifier": VALID_USER["email"],
        "password": "wrongpassword"
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient):
    reg = await client.post(f"{BASE}/register", json=VALID_USER)
    refresh_token = reg.json()["tokens"]["refresh_token"]

    response = await client.post(f"{BASE}/refresh", json={
        "refresh_token": refresh_token
    })
    assert response.status_code == 200
    assert "access_token" in response.json()