import json
from datetime import date
from functools import wraps

import requests
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import CarMake, CarModel
from .restapis import analyze_review_sentiments, get_request, post_review


def error(message, status=400):
    return JsonResponse({"status": status, "error": message}, status=status)


def api(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        try:
            if request.method == "POST" and request.body:
                body = json.loads(request.body)
                if not isinstance(body, dict):
                    return error("Expected a JSON object.")
                request.data = body
            else:
                request.data = {}
            return view(request, *args, **kwargs)
        except requests.RequestException as exc:
            if exc.response is not None and exc.response.status_code == 404:
                return error("Dealer not found.", 404)
            return error("A dealership service is unavailable. Please try again.", 502)
        except ValidationError as exc:
            return error(" ".join(exc.messages))
        except (KeyError, ValueError, TypeError, OverflowError):
            return error("Check the required fields and their formats.")

    return wrapped


def field(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"Please enter {key}.")
    return value if key == "password" else value.strip()


def identity(user):
    if not user.is_authenticated:
        return JsonResponse({"userName": "", "status": "Anonymous"})
    return JsonResponse(
        {
            "userName": user.username,
            "status": "Authenticated",
            "firstName": user.first_name,
            "lastName": user.last_name,
        }
    )


@never_cache
@ensure_csrf_cookie
@require_GET
def session(request):
    return identity(request.user)


@require_POST
@api
def login_user(request):
    user = authenticate(
        request,
        username=field(request.data, "userName"),
        password=field(request.data, "password"),
    )
    if user is None:
        return error("Incorrect username or password.", 401)
    login(request, user)
    return identity(user)


@require_http_methods(["GET", "POST"])
def logout_request(request):
    logout(request)
    if request.POST.get("home"):
        return redirect("/")
    return JsonResponse({"userName": "", "status": "Logged out"})


@require_POST
@api
def registration(request):
    data = request.data
    user = User(
        username=field(data, "userName"),
        first_name=field(data, "firstName"),
        last_name=field(data, "lastName"),
        email=field(data, "email"),
    )
    user.full_clean(exclude=["password"], validate_unique=False)
    password = field(data, "password")
    validate_password(password, user)
    user.set_password(password)
    try:
        with transaction.atomic():
            user.save()
    except IntegrityError:
        return error("That username is already registered.", 409)
    login(request, user)
    return identity(user)


@require_GET
@api
def get_dealerships(request, state=None):
    dealers = get_request("fetchDealers", None if state == "All" else state)
    return JsonResponse({"status": 200, "dealers": dealers})


@require_GET
@api
def get_dealer_details(request, dealer_id):
    dealer = get_request("fetchDealer", dealer_id)
    if not dealer:
        return error("Dealer not found.", 404)
    return JsonResponse({"status": 200, "dealer": dealer})


@require_GET
@api
def get_dealer_reviews(request, dealer_id):
    reviews = get_request("fetchReviews/dealer", dealer_id)
    for review in reviews:
        review["sentiment"] = analyze_review_sentiments(review["review"])
    return JsonResponse({"status": 200, "reviews": reviews})


@require_GET
def get_cars(request):
    models = CarModel.objects.select_related("car_make").order_by(
        "car_make__name", "name", "year"
    )
    return JsonResponse(
        {
            "status": 200,
            "CarMakes": list(
                CarMake.objects.order_by("name").values_list("name", flat=True)
            ),
            "CarModels": [
                {
                    "CarMake": m.car_make.name,
                    "CarModel": m.name,
                    "type": m.type,
                    "year": m.year,
                }
                for m in models
            ],
        }
    )


@require_GET
@api
def analyze_review(request, text):
    return JsonResponse({"sentiment": analyze_review_sentiments(text)})


@require_POST
@api
def add_review(request):
    if not request.user.is_authenticated:
        return error("Log in to write a review.", 401)
    data = request.data
    text = field(data, "review")
    purchased = date.fromisoformat(field(data, "purchase_date"))
    year = int(str(data["car_year"]))
    dealer_id = int(str(data["dealership"]))
    if (
        len(text) > 2000
        or purchased > date.today()
        or data.get("purchase") is not True
        or not 2015 <= year <= 2023
        or dealer_id < 1
    ):
        return error("Check the purchase date, year, dealership and review length.")
    make, model = field(data, "car_make"), field(data, "car_model")
    if not CarModel.objects.filter(car_make__name=make, name=model).exists():
        return error("Choose a listed car make and model.")
    saved = post_review(
        {
            "name": request.user.get_full_name() or request.user.username,
            "dealership": dealer_id,
            "review": text,
            "purchase": True,
            "purchase_date": purchased.isoformat(),
            "car_make": make,
            "car_model": model,
            "car_year": year,
        }
    )
    return JsonResponse({"status": 200, "review": saved})


@require_GET
def health(request):
    return (
        JsonResponse({"status": "ok"})
        if CarMake.objects.exists()
        else error("No car makes", 503)
    )
