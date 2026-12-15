from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Question


engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
Base.metadata.create_all(bind=engine)


def build_client():
    def override_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_db
    return TestClient(app)


def test_register_group_creator_and_mandatory_plan_flow():
    with build_client() as client:
        response = client.post("/api/v1/auth/register", json={"name": "Ada Learner", "email": "ADA@example.com", "password": "long-password-123"})
        assert response.status_code == 201
        user = response.json()
        assert user["email"] == "ada@example.com"
        group = client.post("/api/v1/groups", json={"name": "Algorithms club", "description": "Weekly practice"})
        assert group.status_code == 201
        assert client.get("/api/v1/groups").json()[0]["role"] == "admin"
        preflight = client.options("/api/v1/questions", headers={"Origin": "http://127.0.0.1:3000", "Access-Control-Request-Method": "GET"})
        assert preflight.headers["access-control-allow-origin"] == "http://127.0.0.1:3000"
        db = TestingSession()
        question = Question(title="Pair Sum", statement="Find two distinct values whose sum equals the target.", topic="Hash maps", test_cases=[])
        db.add(question); db.commit(); db.refresh(question)
        question_id = question.id
        db.close()
        attempt = client.post("/api/v1/attempts", params={"question_id": question_id})
        assert attempt.status_code == 201
        assert client.post("/api/v1/attempts", params={"question_id": question_id, "mode": "assessment"}).status_code == 409
        aid = attempt.json()["id"]
        source = {"language": "python", "source_code": "print('hello')"}
        assert client.post(f"/api/v1/attempts/{aid}/run", json=source).status_code == 409
        plan = {"understanding": "Find two indices.", "approach": "Track prior values.", "data_structures": ["Hash map"], "structure_reason": "Constant-time lookups.", "time_complexity": "O(n)", "space_complexity": "O(n)", "edge_cases": "Duplicate values."}
        assert client.post(f"/api/v1/attempts/{aid}/plan", json=plan).status_code == 201
        assert client.post(f"/api/v1/attempts/{aid}/plan", json=plan).json()["version"] == 2
        assert client.post(f"/api/v1/attempts/{aid}/run", json=source).status_code == 503
        assert len(client.get(f"/api/v1/attempts/{aid}/plan").json()) == 2


def test_unauthenticated_protected_group_creation_is_rejected():
    with build_client() as client:
        assert client.post("/api/v1/groups", json={"name": "Private group"}).status_code == 401

