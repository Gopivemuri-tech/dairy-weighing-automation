from django.core.management.base import BaseCommand
from weighing.models import Center


DEMO_CENTERS = [
    ("101", "Sample Dairy Center", "R01"),
    ("102", "Demo Collection Center", "R01"),
    ("205", "Village Milk Center", "R02"),
]


class Command(BaseCommand):
    help = "Create generic demo centers for the public portfolio project."

    def handle(self, *args, **options):
        created = 0

        for code, name, route in DEMO_CENTERS:
            _, was_created = Center.objects.using("default").update_or_create(
                code=code,
                defaults={"name": name, "route_code": route},
            )
            if was_created:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo centers ready. {created} new center(s) created."
            )
        )
