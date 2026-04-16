import pytest
from httpx import AsyncClient

BASE_AUTH = "/api/v1/auth"
BASE_USERS = "/api/v1/users"
BASE_GISTS = "/api/v1/gists"

USER_A = {"username": "follower_a", "email": "fa@example.com", "password": "pass1234", "display_name": "A"}
USER_B = {"username": "followee_b", "email": "fb@example.com", "password": "pass1234", "display_name": "B"}


async def register_and_login(client: AsyncClient, user: dict) -> str:
    reg = await client.post(f"{BASE_AUTH}/register", json=user)
    return reg.json()["tokens"]["access_token"]


@pytest.mark.asyncio
async def test_follow_and_unfollow(client: AsyncClient):
    token_a = await register_and_login(client, USER_A)
    await register_and_login(client, USER_B)

    # follow
    follow = await client.post(
        f"{BASE_USERS}/{USER_B['username']}/follow",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert follow.status_code == 200
    assert follow.json()["is_accepted"] is True

    # follow again should fail
    duplicate = await client.post(
        f"{BASE_USERS}/{USER_B['username']}/follow",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert duplicate.status_code == 409

    # unfollow
    unfollow = await client.delete(
        f"{BASE_USERS}/{USER_B['username']}/follow",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert unfollow.status_code == 200


@pytest.mark.asyncio
async def test_cannot_follow_yourself(client: AsyncClient):
    token_a = await register_and_login(client, USER_A)
    response = await client.post(
        f"{BASE_USERS}/{USER_A['username']}/follow",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_love_and_unlove_gist(client: AsyncClient):
    token_a = await register_and_login(client, USER_A)
    token_b = await register_and_login(client, USER_B)

    # B creates a gist
    gist = await client.post(
        f"{BASE_GISTS}/",
        json={"content": "Love this!"},
        headers={"Authorization": f"Bearer {token_b}"}
    )
    gist_id = gist.json()["id"]

    # A loves it
    love = await client.post(
        f"{BASE_GISTS}/{gist_id}/love",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert love.status_code == 200
    assert love.json()["is_loved"] is True
    assert love.json()["love_count"] == 1

    # A loves again should fail
    duplicate = await client.post(
        f"{BASE_GISTS}/{gist_id}/love",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert duplicate.status_code == 409

    # A unloves
    unlove = await client.delete(
        f"{BASE_GISTS}/{gist_id}/love",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert unlove.status_code == 200
    assert unlove.json()["is_loved"] is False
    assert unlove.json()["love_count"] == 0