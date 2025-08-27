import pytest
import asyncio
import sys
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.db import Base, get_session
from app.main import app
from app.config import settings

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

TEST_DATABASE_URL = settings.DATABASE_URL.replace("db", "localhost")

engine = create_async_engine(TEST_DATABASE_URL)
TestingSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def override_get_session():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_session] = override_get_session


@pytest.fixture(scope="function", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="module")
async def async_client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client


@pytest.mark.asyncio
async def test_create_question(async_client: AsyncClient):
    response = await async_client.post("/questions/", json={"text": "What is FastAPI?"})
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == "What is FastAPI?"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_get_questions(async_client: AsyncClient):
    await async_client.post("/questions/", json={"text": "First Question"})

    response = await async_client.get("/questions/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["text"] == "First Question"


@pytest.mark.asyncio
async def test_create_question_with_empty_text(async_client: AsyncClient):
    response = await async_client.post("/questions/", json={"text": ""})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_answer_with_empty_text(async_client: AsyncClient):
    question_response = await async_client.post(
        "/questions/", json={"text": "A question"}
    )
    question_id = question_response.json()["id"]
    response = await async_client.post(
        f"/questions/{question_id}/answers/",
        json={"text": "", "user_id": "test_user"},
    )
    assert response.status_code == 422
