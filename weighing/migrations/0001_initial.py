from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Center",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=20, unique=True)),
                ("name", models.CharField(max_length=120)),
                ("route_code", models.CharField(blank=True, max_length=30)),
            ],
            options={"ordering": ["code"]},
        ),
        migrations.CreateModel(
            name="WeighmentEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField()),
                ("shift", models.CharField(choices=[("AM", "AM"), ("PM", "PM")], max_length=2)),
                ("source", models.CharField(choices=[("GOOD", "Good Milk"), ("SOUR", "Sour Milk")], default="GOOD", max_length=8)),
                ("center_code", models.CharField(max_length=20)),
                ("center_name", models.CharField(blank=True, max_length=120)),
                ("route_code", models.CharField(blank=True, max_length=30)),
                ("milk_type", models.CharField(choices=[("CM", "Cow Milk"), ("BM", "Buffalo Milk")], max_length=2)),
                ("sample_code", models.PositiveIntegerField()),
                ("can_capacity", models.PositiveSmallIntegerField(choices=[(40, "40 kg"), (42, "42 kg"), (45, "45 kg")], default=40)),
                ("cans", models.PositiveIntegerField()),
                ("quantity", models.DecimalField(decimal_places=2, max_digits=10)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-id"]},
        ),
        migrations.AddConstraint(
            model_name="weighmententry",
            constraint=models.UniqueConstraint(
                fields=("date", "shift", "center_code", "sample_code"),
                name="unique_weighment_sample_per_center_shift",
            ),
        ),
    ]
