import secrets
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import Client, TestCase

from .microservices.app import app


class CarsTests(TestCase):
    def setUp(self):
        self.account = dict(
            userName="driver",
            password=secrets.token_urlsafe(24),
            firstName="Jamie",
            lastName="Parker",
            email="driver@example.com",
        )
        self.review = dict(
            name="Spoof",
            dealership="15",
            purchase=True,
            review="Great!",
            car_make="Audi",
            car_model="A4",
            car_year="2021",
            purchase_date="2023-05-01",
        )

    def post(self, path, body):
        return self.client.post(
            "/djangoapp/" + path, body, content_type="application/json"
        )

    def test_authentication(self):
        self.assertEqual(
            self.post("register", self.account).json()["status"], "Authenticated"
        )
        self.assertTrue(
            User.objects.get(username="driver").check_password(self.account["password"])
        )
        self.assertEqual(self.post("register", self.account).status_code, 409)
        self.assertEqual(
            self.client.get("/djangoapp/session").json()["userName"], "driver"
        )
        self.client.post("/djangoapp/logout")
        self.assertEqual(
            self.client.get("/djangoapp/session").json()["status"], "Anonymous"
        )
        self.assertEqual(
            self.post("login", dict(self.account, password="wrong")).status_code, 401
        )
        self.assertEqual(
            self.post("login", self.account).json()["status"], "Authenticated"
        )

    def test_validation(self):
        for invalid in ({"userName": " "}, {"email": "invalid"}, {"password": "short"}):
            self.assertEqual(
                self.post("register", {**self.account, **invalid}).status_code, 400
            )
        self.assertEqual(self.post("register", "{").status_code, 400)
        self.assertFalse(User.objects.exists())

    def test_csrf(self):
        self.client = Client(enforce_csrf_checks=True)
        self.assertEqual(self.post("register", self.account).status_code, 403)
        self.client.get("/djangoapp/session")
        self.assertIn("csrftoken", self.client.cookies)

    @patch("djangoapp.views.post_review")
    def test_review(self, post):
        self.assertEqual(self.post("add_review", self.review).status_code, 401)
        self.post("register", self.account)
        for invalid in (
            {"car_model": "unknown"},
            {"review": " "},
            {"purchase_date": "2999-01-01"},
            {"car_year": 2024},
            {"car_make": "Toyota"},
        ):
            self.assertEqual(
                self.post("add_review", {**self.review, **invalid}).status_code, 400
            )
        post.assert_not_called()
        post.return_value = {"id": 51}
        self.assertEqual(
            self.post("add_review", self.review).json()["review"]["id"], 51
        )
        self.assertEqual(post.call_args.args[0]["name"], "Jamie Parker")

    def test_car_data(self):
        result = self.client.get("/djangoapp/get_cars").json()
        self.assertEqual(len(result["CarModels"]), 110)
        self.assertEqual(
            set(result["CarMakes"]), {row["CarMake"] for row in result["CarModels"]}
        )

    @patch("djangoapp.views.get_request")
    def test_missing_or_offline_dealer(self, service):
        service.return_value = []
        self.assertEqual(self.client.get("/djangoapp/dealer/99").status_code, 404)
        service.side_effect = requests.Timeout()
        self.assertEqual(self.client.get("/djangoapp/get_dealers").status_code, 502)

    def test_sentiment(self):
        client = app.test_client()
        self.assertEqual(
            client.get("/analyze/Fantastic%20services").json["sentiment"], "positive"
        )
        self.assertEqual(
            client.post("/analyze", json={"text": "Terrible / awful!"}).json[
                "sentiment"
            ],
            "negative",
        )
        self.assertEqual(client.post("/analyze", json={"text": " "}).status_code, 400)
