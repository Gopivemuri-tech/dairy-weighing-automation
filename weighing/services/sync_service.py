from django.db import connections, transaction
from weighing.models import WeighmentEntry


def server_available():
    try:
        with connections["server"].cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return True, ""
    except Exception as exc:
        return False, str(exc)


def sync_local_to_server():
    ok, error = server_available()
    if not ok:
        return {"ok": False, "pushed": 0, "deleted": 0, "error": error}

    local_rows = list(WeighmentEntry.objects.using("default").all().order_by("id"))

    pushed_ids = []
    pushed = 0

    try:
        for row in local_rows:
            defaults = {
                "source": row.source,
                "center_name": row.center_name,
                "route_code": row.route_code,
                "milk_type": row.milk_type,
                "can_capacity": row.can_capacity,
                "cans": row.cans,
                "quantity": row.quantity,
            }

            WeighmentEntry.objects.using("server").update_or_create(
                date=row.date,
                shift=row.shift,
                center_code=row.center_code,
                sample_code=row.sample_code,
                defaults=defaults,
            )
            pushed_ids.append(row.id)
            pushed += 1

    except Exception as exc:
        return {"ok": False, "pushed": pushed, "deleted": 0, "error": str(exc)}

    deleted = 0
    if pushed_ids:
        with transaction.atomic(using="default"):
            qs = WeighmentEntry.objects.using("default").filter(id__in=pushed_ids)
            deleted = qs.count()
            qs.delete()

    return {"ok": True, "pushed": pushed, "deleted": deleted, "error": ""}
