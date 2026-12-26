from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class CarMake(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class CarModel(models.Model):
    TYPES = (
        "SUV",
        "Sedan",
        "Hatchback",
        "Coupe",
        "Minivan",
        "Convertible",
        "Pickup",
        "Wagon",
    )
    car_make = models.ForeignKey(
        CarMake, on_delete=models.CASCADE, related_name="models"
    )
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=[(t, t) for t in TYPES])
    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(2015), MaxValueValidator(2023)]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["car_make", "name", "year"], name="unique_model_year"
            )
        ]

    def __str__(self):
        return f"{self.car_make} {self.name} ({self.year})"
