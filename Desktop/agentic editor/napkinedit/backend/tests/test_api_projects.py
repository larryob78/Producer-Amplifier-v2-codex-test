# napkinedit/backend/tests/test_api_projects.py
import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.mark.asyncio
async def test_create_project():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/projects/", json={
            "name": "Test Project",
            "brief": {"goal": "grab_attention", "platform": "tiktok", "duration": 30, "mood": "energetic"},
        })
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"].startswith("proj_")
    assert data["name"] == "Test Project"


@pytest.mark.asyncio
async def test_list_projects():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/projects/", json={
            "name": "List Test",
            "brief": {"goal": "grab_attention", "platform": "tiktok", "duration": 30, "mood": "energetic"},
        })
        resp = await client.get("/projects/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
