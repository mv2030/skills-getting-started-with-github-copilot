from copy import deepcopy
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest

from src import app as app_module


@pytest.fixture
def client():
    activities = {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["student@mergington.edu"],
        }
    }
    with patch.object(app_module, "activities", deepcopy(activities)):
        yield TestClient(app_module.app)


def test_get_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert "Chess Club" in response.json()
    assert response.json()["Chess Club"]["participants"] == [
        "student@mergington.edu"
    ]


def test_signup_adds_student(client):
    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "new-student@mergington.edu"},
    )

    assert response.status_code == 200
    assert (
        "new-student@mergington.edu"
        in app_module.activities["Chess Club"]["participants"]
    )


def test_duplicate_signup_returns_conflict(client):
    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 409
    assert app_module.activities["Chess Club"]["participants"] == [
        "student@mergington.edu"
    ]


def test_signup_unknown_activity_returns_not_found(client):
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_student(client):
    response = client.delete(
        "/activities/Chess%20Club/unregister",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 200
    assert app_module.activities["Chess Club"]["participants"] == []


def test_unregister_missing_student_returns_not_found(client):
    response = client.delete(
        "/activities/Chess%20Club/unregister",
        params={"email": "missing@mergington.edu"},
    )

    assert response.status_code == 404
    assert (
        response.json()["detail"]
        == "Student is not signed up for this activity"
    )


def test_unregister_unknown_activity_returns_not_found(client):
    response = client.delete(
        "/activities/Unknown%20Club/unregister",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
