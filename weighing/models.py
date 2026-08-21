from django.core.exceptions import ValidationError
from django.db import models


class Center(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    route_code = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class WeighmentEntry(models.Model):
    SHIFT_CHOICES = [("AM", "AM"), ("PM", "PM")]
    MILK_CHOICES = [("CM", "Cow Milk"), ("BM", "Buffalo Milk")]
    SOURCE_CHOICES = [("GOOD", "Good Milk"), ("SOUR", "Sour Milk")]
    CAPACITY_CHOICES = [(40, "40 kg"), (42, "42 kg"), (45, "45 kg")]

    date = models.DateField()
    shift = models.CharField(max_length=2, choices=SHIFT_CHOICES)
    source = models.CharField(max_length=8, choices=SOURCE_CHOICES, default="GOOD")

    center_code = models.CharField(max_length=20)
    center_name = models.CharField(max_length=120, blank=True)
    route_code = models.CharField(max_length=30, blank=True)

    milk_type = models.CharField(max_length=2, choices=MILK_CHOICES)
    sample_code = models.PositiveIntegerField()
    can_capacity = models.PositiveSmallIntegerField(choices=CAPACITY_CHOICES, default=40)
    cans = models.PositiveIntegerField()
    quantity = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["date", "shift", "center_code", "sample_code"],
                name="unique_weighment_sample_per_center_shift",
            )
        ]

    @property
    def maximum_weight(self):
        return self.can_capacity * self.cans

    def clean(self):
        if self.cans <= 0:
            raise ValidationError({"cans": "Number of cans must be greater than zero."})
        if self.quantity <= 0:
            raise ValidationError({"quantity": "Weight must be greater than zero."})
        if float(self.quantity) > float(self.maximum_weight):
            raise ValidationError(
                {"quantity": f"Over Weight of Capacity. Maximum allowed is {self.maximum_weight} kg."}
            )

    def __str__(self):
        return f"{self.date} {self.shift} - {self.center_code} - {self.sample_code}"
