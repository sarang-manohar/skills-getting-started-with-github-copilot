import pytest
from fastapi.testclient import TestClient

from src.app import activities, app

ACTIVITY_NAME = "Test Activity"
ACTIVITY_URL = "/activities/Test%20Activity/signup"
STUDENT_EMAIL = "student@mergington.edu"
OTHER_EMAIL = "another-student@mergington.edu"


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def test_activity(monkeypatch):
    activity = {
        "description": "Activity used in API tests",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 10,
        "participants": [],
    }
    monkeypatch.setitem(activities, ACTIVITY_NAME, activity)
    return activity


def test_signup_adds_participant(client, test_activity):
    # Arrange
    email = STUDENT_EMAIL

    # Act
    response = client.post(ACTIVITY_URL, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {ACTIVITY_NAME}"}
    assert client.get("/activities").json()[ACTIVITY_NAME]["participants"] == [email]


def test_signup_rejects_duplicate_participant(client, test_activity):
    # Arrange
    test_activity["participants"].append(STUDENT_EMAIL)

    # Act
    response = client.post(ACTIVITY_URL, params={"email": STUDENT_EMAIL})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert test_activity["participants"] == [STUDENT_EMAIL]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    unknown_activity_url = "/activities/Unknown%20Activity/signup"

    # Act
    response = client.post(unknown_activity_url, params={"email": STUDENT_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client, test_activity):
    # Arrange
    test_activity["participants"].extend([STUDENT_EMAIL, OTHER_EMAIL])

    # Act
    response = client.delete(ACTIVITY_URL, params={"email": STUDENT_EMAIL})

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {STUDENT_EMAIL} from {ACTIVITY_NAME}"
    }
    assert client.get("/activities").json()[ACTIVITY_NAME]["participants"] == [OTHER_EMAIL]


def test_unregister_rejects_unregistered_participant(client, test_activity):
    # Arrange
    test_activity["participants"].append(OTHER_EMAIL)

    # Act
    response = client.delete(ACTIVITY_URL, params={"email": STUDENT_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert test_activity["participants"] == [OTHER_EMAIL]


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    unknown_activity_url = "/activities/Unknown%20Activity/signup"

    # Act
    response = client.delete(unknown_activity_url, params={"email": STUDENT_EMAIL})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
