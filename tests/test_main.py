from fastapi.testclient import TestClient

import app.main as main


class FakeResult:
    def __init__(self, rows):
        self.result_rows = rows


class FakeClient:
    def __init__(self):
        self.inserted = []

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
    with TestClient(main.app) as test_client:
        response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_track_event(monkeypatch):
    fake = setup_client(monkeypatch)
    with TestClient(main.app) as test_client:
        response = test_client.post(
            "/events",
            json={"event_type": "page_view", "page": "/", "user_id": "user-1"},
        )
    assert response.status_code == 201
    assert len(fake.inserted) == 1
    assert fake.inserted[0][0] == "events"


def test_reject_invalid_event(monkeypatch):
    setup_client(monkeypatch)
    with TestClient(main.app) as test_client:
        response = test_client.post("/events", json={"event_type": "", "page": "/"})
    assert response.status_code == 422


def test_analytics_endpoints(monkeypatch):
    setup_client(monkeypatch)
    with TestClient(main.app) as test_client:
        summary = test_client.get("/analytics/summary")
        pages = test_client.get("/analytics/pages")
        kinds = test_client.get("/analytics/event-types")
    assert summary.json() == {"total_events": 12, "unique_users": 4}
    assert pages.json()["pages"][0] == {"page": "/", "views": 8}
    assert kinds.json()["event_types"][0] == {"event_type": "page_view", "total": 9}
