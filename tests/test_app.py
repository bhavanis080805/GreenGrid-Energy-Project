import pytest

from app.app import app, calculate_summary, get_facilities


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("APP_FORCE_FAILURE", raising=False)

    app.config.update(TESTING=True)

    with app.test_client() as test_client:
        yield test_client


def test_application_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_facility_information(client):
    response = client.get("/api/facilities")

    assert response.status_code == 200

    data = response.json["facilities"]

    assert len(data) == 3
    assert data[0]["name"] == "Coimbatore Solar Park"


def test_total_generation():
    facilities = get_facilities()
    summary = calculate_summary(facilities)

    assert summary["total_generation"] == 690


def test_offline_facility_count():
    facilities = get_facilities()
    summary = calculate_summary(facilities)

    assert summary["offline_facilities"] == 1


def test_controlled_failure(client, monkeypatch):
    monkeypatch.setenv("APP_FORCE_FAILURE", "true")

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json["status"] == "unhealthy"
