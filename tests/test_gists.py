import pytest
from httpx import AsyncClient

BASE_AUTH = "/api/v1/auth"
BASE_GISTS = "/api/v1/gists"

USER_A = {
    "username": "usera",
    "email": "usera@example.com",
    "password": "password123",
    "display_name": "User A"
}

USER_B = {
    "username": "userb",
    "email": "userb@example.com",
    "password": "password123",
    "display_name": "User B"
}


async def register_and_login(client: AsyncClient, user: dict) -> str:
    """Helper — register a user and return their access token."""
    reg = await client.post(f"{BASE_AUTH}/register", json=user)
    return reg.json()["tokens"]["access_token"]


@pytest.mark.asyncio
async def test_create_gist(client: AsyncClient):
    token = await register_and_login(client, USER_A)
    response = await client.post(
        f"{BASE_GISTS}/",
        json={"content": "This is my first gist! #NaijaVibes"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "This is my first gist! #NaijaVibes"
    assert data["gist_type"] == "original"
    assert data["love_count"] == 0
    assert data["is_loved"] is False


@pytest.mark.asyncio
async def test_create_gist_unauthenticated(client: AsyncClient):
    response = await client.post(
        f"{BASE_GISTS}/",
        json={"content": "This should fail"}
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_gist(client: AsyncClient):
    token = await register_and_login(client, USER_A)
    create = await client.post(
        f"{BASE_GISTS}/",
        json={"content": "Hello Naija!"},
        headers={"Authorization": f"Bearer {token}"}
    )
    gist_id = create.json()["id"]

    response = await client.get(f"{BASE_GISTS}/{gist_id}")
    assert response.status_code == 200
    assert response.json()["id"] == gist_id


@pytest.mark.asyncio
async def test_delete_gist(client: AsyncClient):
    token = await register_and_login(client, USER_A)
    create = await client.post(
        f"{BASE_GISTS}/",
        json={"content": "Delete me"},
        headers={"Authorization": f"Bearer {token}"}
    )
    gist_id = create.json()["id"]

    response = await client.delete(
        f"{BASE_GISTS}/{gist_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200

    # should be gone now
    get = await client.get(f"{BASE_GISTS}/{gist_id}")
    assert get.status_code == 404


@pytest.mark.asyncio
async def test_feed_shows_followed_users_gists(client: AsyncClient):
    token_a = await register_and_login(client, USER_A)
    token_b = await register_and_login(client, USER_B)

    # B creates a gist
    await client.post(
        f"{BASE_GISTS}/",
        json={"content": "User B gist"},
        headers={"Authorization": f"Bearer {token_b}"}
    )

    # A follows B
    await client.post(
        f"/api/v1/users/{USER_B['username']}/follow",
        headers={"Authorization": f"Bearer {token_a}"}
    )

    # A's feed should contain B's gist
    feed = await client.get(
        f"{BASE_GISTS}/feed",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert feed.status_code == 200
    contents = [g["content"] for g in feed.json()["gists"]]
    assert "User B gist" in contents