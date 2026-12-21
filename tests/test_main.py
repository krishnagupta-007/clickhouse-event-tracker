from fastapi.testclient import TestClient
import app.main as main


class FakeResult:
    def __init__(self, rows):
        self.result_rows = rows


class FakeClient:
    def __init__(self):
        self.inserted = []
        self.available = True

    def ping(self):
        return self.available

    def insert(self, table, rows, column_names):
        self.inserted.append((table, rows, column_names))

    def query(self, sql):
        if "uniqExact" in sql:
            return FakeResult([(12, 4)])
        if "GROUP BY page" in sql:
            return FakeResult([("/", 8), ("/about", 4)])
        return FakeResult([("page_view", 9), ("signup", 3)])


def setup_client(monkeypatch):
    client = FakeClient()
    monkeypatch.setattr(main, "init_db", lambda: None)
    monkeypatch.setattr(main, "get_client", lambda: client)
    return client


def test_health(monkeypatch):
    setup_client(monkeypatch)
    with TestClient(main.app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "reachable"


def test_health_reports_database_failure(monkeypatch):
    fake = setup_client(monkeypatch)
    fake.available = False
    with TestClient(main.app) as client:
        response = client.get("/health")
    assert response.status_code == 503


def test_track_event(monkeypatch):
    fake = setup_client(monkeypatch)
    with TestClient(main.app) as client:
        response = client.post(
            "/events",
            json={"event_type": "page_view", "page": "/", "user_id": "user-1"},
        )
    assert response.status_code == 201
    assert response.json()["accepted"] == 1
    assert len(fake.inserted) == 1
    assert fake.inserted[0][0] == "events"


def test_batch_event_ingestion(monkeypatch):
    fake = setup_client(monkeypatch)
    events = [
        {"event_type": "page_view", "page": "/", "user_id": "user-1"},
        {"event_type": "signup", "page": "/join", "user_id": "user-2"},
    ]
    with TestClient(main.app) as client:
        response = client.post("/events/batch", json=events)
    assert response.status_code == 201
    assert response.json()["accepted"] == 2
    assert len(fake.inserted[0][1]) == 2


def test_reject_invalid_event(monkeypatch):
    setup_client(monkeypatch)
    with TestClient(main.app) as client:
        response = client.post("/events", json={"event_type": "", "page": "/"})
    assert response.status_code == 422


def test_reject_empty_batch(monkeypatch):
    setup_client(monkeypatch)
    with TestClient(main.app) as client:
        assert client.post("/events/batch", json=[]).status_code == 422


def test_analytics_endpoints(monkeypatch):
    setup_client(monkeypatch)
    with TestClient(main.app) as client:
        summary = client.get("/analytics/summary")
        pages = client.get("/analytics/pages")
        kinds = client.get("/analytics/event-types")
    assert summary.json() == {"total_events": 12, "unique_users": 4}
    assert pages.json()["pages"][0] == {"page": "/", "views": 8}
    assert kinds.json()["event_types"][0] == {"event_type": "page_view", "total": 9}
