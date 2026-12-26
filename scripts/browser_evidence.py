"""Run under a dedicated 1440x1000 Xvfb display to capture real browser chrome."""

import json
import os
import secrets
import sys
from pathlib import Path
from urllib.parse import urlparse

from PIL import ImageGrab
from playwright.sync_api import expect, sync_playwright

local = len(sys.argv) == 1
base = "http://127.0.0.1:8000" if local else sys.argv[1].rstrip("/")
if not local and (urlparse(base).scheme != "https" or not urlparse(base).hostname):
    raise SystemExit("Supply the deployed public HTTPS URL")
display = os.environ["EVIDENCE_DISPLAY"]
shots = Path("assessment_evidence/screenshots")
shots.mkdir(parents=True, exist_ok=True)


def capture(name):
    page.mouse.move(1, 1)
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    ImageGrab.grab(xdisplay=display).save(shots / (name + ".png"))
    print(name, page.url, flush=True)


def visit(path):
    response = page.goto(base + path, timeout=90000)
    assert response.ok, (response.status, path)


def account(name):
    return json.loads(Path(".local", name + ".json").read_text())


def submit(label):
    page.get_by_role("button", name=label, exact=True).click()


def register():
    suffix = secrets.token_hex(5)
    details = {
        "userName": "driver_" + suffix,
        "firstName": "Jamie",
        "lastName": "Parker",
        "email": f"jamie.{suffix}@example.com",
        "password": secrets.token_urlsafe(24),
    }
    visit("/register")
    for key, value in details.items():
        page.locator(f'[name="{key}"]').fill(value)
    submit("Register")
    expect(page.locator(".account strong")).to_have_text(details["userName"])
    return details


def sign_in(details):
    visit("/login")
    for key in ("userName", "password"):
        page.locator(f'[name="{key}"]').fill(details[key])
    submit("Login")
    expect(page.locator(".account strong")).to_have_text(details["userName"])


def run():
    if local:
        visit("/admin/")
        page.locator("#id_username").fill("root")
        page.locator("#id_password").fill(account("root")["password"])
        submit("Log in")
        expect(page.locator("#user-tools")).to_contain_text("root")
        expect(page.locator("#content")).to_contain_text("Car models")
        capture("admin_login")
        page.locator("#logout-form button").click()
        expect(page.locator("body")).to_contain_text("Logged out")
        capture("admin_logout")
        page.context.clear_cookies()
    visit("/")
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    if not local:
        capture("deployed_landingpage")
    for path in ("/about", "/contact"):
        visit(path)
        expect(page.locator('nav [aria-current="page"]')).to_have_attribute(
            "href", path
        )
        page.wait_for_function(
            "Array.from(document.images).every(i => i.naturalWidth > 0)"
        )
    visit("/dealers")
    expect(page.locator("tbody tr")).to_have_count(50)
    expect(page.get_by_text("Review Dealer")).to_have_count(0)
    if local:
        capture("get_dealers")
    visit("/postreview/15")
    expect(page).to_have_url(base + "/login")
    credentials = register()
    submit("Logout")
    expect(page).to_have_url(base + "/")
    sign_in(account("driver_demo") if local else credentials)
    expect(page.locator("tbody tr")).to_have_count(50)
    expect(page.get_by_text("Review Dealer")).to_be_visible()
    capture("get_dealers_loggedin" if local else "deployed_loggedin")
    page.locator("#state").select_option("Kansas")
    expect(page.locator("tbody tr")).to_have_count(1)
    expect(page.locator("tbody")).to_contain_text("Topeka")
    if local:
        capture("dealersbystate")
    page.locator("#state").select_option("")
    page.locator('a[href="/dealer/15"]').click()
    expect(page.locator("article").first).to_be_visible()
    previous = page.locator("article").count()
    capture("dealer_id_reviews" if local else "deployed_dealer_detail")
    page.get_by_role("link", name="Post Review").click()
    review = "Fantastic services! My salesperson explained every fee on the invoice. I drove home in my Audi that afternoon."
    if previous > 3:
        review = "The team found a quiet route for my test drive and walked me through the warranty. Excellent service from start to finish."
    page.locator("#review").fill(review)
    page.locator('[name="car_make"]').select_option("Audi")
    page.locator('[name="car_model"]').select_option("A4")
    page.locator('[name="car_year"]').fill("2021")
    page.locator('[name="purchase_date"]').fill("2024-04-15")
    if local:
        capture("dealership_review_submission")
    with page.expect_response(base + "/djangoapp/add_review") as saved:
        submit("Post Review")
    assert saved.value.ok, saved.value.status
    expect(page).to_have_url(base + "/dealer/15")
    expect(page.locator("article").first).to_contain_text(review)
    page.reload()
    expect(page.locator("article")).to_have_count(previous + 1)
    expect(page.locator("article").first).to_contain_text("Jamie Parker")
    expect(page.locator("article").first).to_contain_text(review)
    capture("added_review" if local else "deployed_add_review")
    visit("/")
    submit("Logout")
    expect(page.get_by_role("link", name="Login")).to_be_visible()
    if not local:
        Path("assessment_evidence/deploymentURL").write_text(base + "/\n")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.environ.get("CHROMIUM_PATH"),
        headless=False,
        env={**os.environ, "DISPLAY": display},
        args=[
            "--window-position=0,0",
            "--window-size=1440,1000",
            "--disable-dev-shm-usage",
        ],
        ignore_default_args=["--enable-automation"],
    )
    page = browser.new_page(no_viewport=True)
    page.set_default_timeout(30000)
    expect.set_options(timeout=30000)
    try:
        run()
    finally:
        browser.close()
