import json
from pathlib import Path


def initiate(apps, schema_editor):
    """Import each distinct make, model and model year from the supplied inventory."""
    make = apps.get_model("djangoapp", "CarMake")
    model = apps.get_model("djangoapp", "CarModel")
    records = Path(__file__).resolve().parents[1] / "database/data/car_records.json"
    for car in json.loads(records.read_text())["cars"]:
        brand, _ = make.objects.get_or_create(name=car["make"])
        model.objects.get_or_create(
            car_make=brand,
            name=car["model"],
            year=car["year"],
            defaults={"type": car["bodyType"]},
        )
