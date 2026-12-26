"""Capture successful curl requests only. Keep login data and cookies private."""

import json
import secrets
import shlex
import subprocess
import tempfile
from pathlib import Path

base = "http://127.0.0.1:8000/djangoapp/"
out = Path("assessment_evidence")
out.mkdir(exist_ok=True)
private = Path(".local")
private.mkdir(mode=0o700, exist_ok=True)
login = private / "driver_demo.json"
if not login.exists():
    login.write_text(
        json.dumps({"userName": "driver_demo", "password": secrets.token_urlsafe(28)})
    )
account = json.loads(login.read_text())
jar = private / "cookies.txt"
header = private / "csrf.header"


def request(path, validate, name=None, payload=None, expected=(200,), session=False):
    args = ["curl", "-sS", "--write-out", r"\nHTTP %{http_code}"]
    if session:
        args.extend(["-b", str(jar), "-c", str(jar)])
    if payload:
        header.write_text("X-CSRFToken: " + csrf_token())
        args.extend(
            [
                "-H",
                "Content-Type: application/json",
                "-H",
                "@" + str(header),
                "--data-binary",
                "@" + str(payload),
            ]
        )
    args.append(base + path)
    result = subprocess.check_output(args, text=True, timeout=60)
    body, status = result.rsplit("\nHTTP ", 1)
    if int(status) not in expected or not validate(json.loads(body)):
        raise RuntimeError(f"Unexpected response from {path}: {status} {body[:160]}")
    if name:
        command = shlex.join(args)
        (out / name).write_text("$ " + command + "\n" + result + "\n")
    print(status, path)


def csrf_token():
    return next(
        row.split()[-1]
        for row in jar.read_text().splitlines()
        if row and not row.startswith("#") and row.split()[-2] == "csrftoken"
    )


def authenticated(data):
    return (
        data.get("status") == "Authenticated"
        and data.get("userName") == account["userName"]
    )


def anonymous(data):
    return data.get("status") == "Anonymous" and data.get("userName") == ""


def capture():
    jar.unlink(missing_ok=True)
    request("session", anonymous, session=True)
    with tempfile.TemporaryDirectory() as folder:
        register = Path(folder) / "register.json"
        register.write_text(
            json.dumps(
                dict(
                    account,
                    firstName="Jamie",
                    lastName="Parker",
                    email="jamie@example.com",
                )
            )
        )
        request(
            "register",
            lambda d: authenticated(d) or d.get("status") == 409,
            payload=register,
            session=True,
            expected=(200, 409),
        )
    request("logout", lambda d: d.get("status") == "Logged out", session=True)
    request("session", anonymous, session=True)
    request("login", authenticated, "loginuser", login, session=True)
    request("session", authenticated, session=True)
    request(
        "logout",
        lambda d: d.get("status") == "Logged out" and d.get("userName") == "",
        "logoutuser",
        session=True,
    )
    request("session", anonymous, session=True)
    request(
        "reviews/dealer/15",
        lambda d: (
            d["reviews"]
            and all(
                r["dealership"] == 15
                and r["review"]
                and r["sentiment"] in {"negative", "positive", "neutral"}
                for r in d["reviews"]
            )
        ),
        "getdealerreviews",
    )
    seed = Path("server/database/data")
    dealers = json.loads((seed / "dealerships.json").read_text())["dealerships"]
    request(
        "get_dealers",
        lambda d: (
            {(r["id"], r["full_name"]) for r in d["dealers"]}
            == {(r["id"], r["full_name"]) for r in dealers}
        ),
        "getalldealers",
    )
    request(
        "dealer/15",
        lambda d: (
            len(d["dealer"]) == 1
            and d["dealer"][0]["id"] == 15
            and d["dealer"][0]["full_name"]
        ),
        "getdealerbyid",
    )
    request(
        "get_dealers/Kansas",
        lambda d: (
            d["dealers"]
            and all(r["state"] == "Kansas" for r in d["dealers"])
            and any(r["city"] == "Topeka" for r in d["dealers"])
        ),
        "getdealersbyState",
    )
    cars = json.loads((seed / "car_records.json").read_text())["cars"]
    request(
        "get_cars",
        lambda d: (
            set(d["CarMakes"]) == {c["make"] for c in cars}
            and {(r["CarMake"], r["CarModel"], r["year"]) for r in d["CarModels"]}
            == {(c["make"], c["model"], c["year"]) for c in cars}
        ),
        "getallcarmakes",
    )
    request(
        "analyze/Fantastic%20services",
        lambda d: d["sentiment"] == "positive",
        "analyzereview",
    )


if __name__ == "__main__":
    try:
        capture()
    finally:
        jar.unlink(missing_ok=True)
        header.unlink(missing_ok=True)
