import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src import app as app_module


class SignupTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "participants": [],
            }
        }
        self.activities_patch = patch.object(app_module, "activities", self.activities)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app_module.app)

    def test_signup_adds_student(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.activities["Chess Club"]["participants"],
            ["student@mergington.edu"],
        )

    def test_duplicate_signup_returns_conflict_without_adding_student(self):
        self.activities["Chess Club"]["participants"].append("student@mergington.edu")

        response = self.client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            self.activities["Chess Club"]["participants"],
            ["student@mergington.edu"],
        )

    def test_unregister_removes_student(self):
        self.activities["Chess Club"]["participants"].append("student@mergington.edu")

        response = self.client.delete(
            "/activities/Chess%20Club/unregister",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.activities["Chess Club"]["participants"], [])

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


if __name__ == "__main__":
    unittest.main()
