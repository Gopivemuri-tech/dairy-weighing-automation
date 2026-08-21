from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings

from weighing.models import Center, WeighmentEntry
from weighing.services.serial_reader import (
    parse_candidates,
    pick_moving_value,
    stabilize_candidates,
)
from weighing.services.sync_service import sync_local_to_server


class SerialParserTests(TestCase):
    def test_parse_candidates(self):
        self.assertEqual(parse_candidates("ST,+078.40 kg\r\n"), [78.40])

    def test_stabilization_filters_small_noise_when_large_value_exists(self):
        values = stabilize_candidates([0.3, 78.4], 78.2)
        self.assertEqual(values, [78.4])

    def test_pick_value_prefers_value_near_last_reading(self):
        self.assertEqual(pick_moving_value([78.2, 78.5], 78.4), 78.5)


class CapacityValidationTests(TestCase):
    def test_over_capacity_is_rejected(self):
        row = WeighmentEntry(
            date="2026-08-21",
            shift="AM",
            source="GOOD",
            center_code="101",
            center_name="Demo",
            milk_type="CM",
            sample_code=1,
            can_capacity=40,
            cans=2,
            quantity=Decimal("85.00"),
        )
        with self.assertRaises(ValidationError):
            row.full_clean()


class SyncTests(TestCase):
    databases = {"default", "server"}

    def setUp(self):
        Center.objects.using("default").create(code="101", name="Demo", route_code="R01")
        WeighmentEntry.objects.using("default").create(
            date="2026-08-21",
            shift="AM",
            source="GOOD",
            center_code="101",
            center_name="Demo",
            route_code="R01",
            milk_type="CM",
            sample_code=10,
            can_capacity=40,
            cans=2,
            quantity=Decimal("78.40"),
        )

    def test_sync_copies_to_server_then_removes_local(self):
        result = sync_local_to_server()
        self.assertTrue(result["ok"])
        self.assertEqual(WeighmentEntry.objects.using("default").count(), 0)
        self.assertEqual(WeighmentEntry.objects.using("server").count(), 1)
