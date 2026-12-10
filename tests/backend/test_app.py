import unittest
from copy import deepcopy
from unittest.mock import patch

from fastapi.testclient import TestClient

from src import app as app_module


class ActivityApiTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "description": "Learn strategies and compete in chess tournaments",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 12,
                "participants": ["student@mergington.edu"],
            }
        }
        self.activities_patch = patch.object(
            app_module,
            "activities",
            deepcopy(self.activities),
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app_module.app)

    def test_get_activities(self):
        response = self.client.get("/activities")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Chess Club", response.json())
        self.assertEqual(
            response.json()["Chess Club"]["participants"],
            ["student@mergington.edu"],
        )

    def test_signup_adds_student(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "new-student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "new-student@mergington.edu",
            app_module.activities["Chess Club"]["participants"],
        )

    def test_duplicate_signup_returns_conflict(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            app_module.activities["Chess Club"]["participants"],
            ["student@mergington.edu"],
        )

    def test_signup_unknown_activity_returns_not_found(self):
        response = self.client.post(
            "/activities/Unknown%20Club/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unregister_removes_student(self):
        response = self.client.delete(
            "/activities/Chess%20Club/unregister",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            app_module.activities["Chess Club"]["participants"],
            [],
        )

    def test_unregister_missing_student_returns_not_found(self):
        response = self.client.delete(
            "/activities/Chess%20Club/unregister",
            params={"email": "missing@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "Student is not signed up for this activity",
        )

    def test_unregister_unknown_activity_returns_not_found(self):
        response = self.client.delete(
            "/activities/Unknown%20Club/unregister",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")


if __name__ == "__main__":
    unittest.main()
