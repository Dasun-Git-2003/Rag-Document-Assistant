from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_api_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "IntelliDocs"
    assert data["status"] == "online"


def test_api_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "embedding_dimension" in data
    assert data["embedding_dimension"] == 768
    assert data["embedding_model"] == "gemini-embedding-2-preview"


def test_collections_crud():
    # 1. List collections
    res = client.get("/api/collections")
    assert res.status_code == 200
    init_total = res.json()["total"]
    assert init_total >= 1  # Default collection exists

    # 2. Create collection
    create_res = client.post("/api/collections", json={"name": "Test Col", "description": "Unit test collection"})
    assert create_res.status_code == 201
    col_id = create_res.json()["id"]

    # 3. Delete collection
    del_res = client.delete(f"/api/collections/{col_id}")
    assert del_res.status_code == 200


def test_stats_endpoint():
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "total_chunks" in data
