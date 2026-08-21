import datetime
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connections
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .models import Center, WeighmentEntry
from .services.serial_reader import DemoWeightReader, SerialWeightReader
from .services.sync_service import server_available, sync_local_to_server


def _current_shift(now=None):
    now = now or datetime.datetime.now()
    return "AM" if now.hour < 12 else "PM"


def dashboard(request):
    centers = Center.objects.using("default").all()
    today = datetime.date.today()

    if request.method == "POST":
        date_value = request.POST.get("date")
        shift = (request.POST.get("shift") or "AM").upper()
        source = (request.POST.get("source") or "GOOD").upper()
        milk_type = (request.POST.get("milk_type") or "CM").upper()

        center_codes = request.POST.getlist("center_code[]")
        sample_codes = request.POST.getlist("sample_code[]")
        capacities = request.POST.getlist("can_capacity[]")
        cans_values = request.POST.getlist("cans[]")
        quantities = request.POST.getlist("quantity[]")

        max_len = max(
            len(center_codes),
            len(sample_codes),
            len(capacities),
            len(cans_values),
            len(quantities),
            0,
        )

        if max_len == 0:
            messages.error(request, "Add at least one weighment row.")
            return redirect("dashboard")

        saved = 0

        for index in range(max_len):
            center_code = (center_codes[index] if index < len(center_codes) else "").strip()
            sample_raw = (sample_codes[index] if index < len(sample_codes) else "").strip()
            capacity_raw = (capacities[index] if index < len(capacities) else "40").strip()
            cans_raw = (cans_values[index] if index < len(cans_values) else "").strip()
            quantity_raw = (quantities[index] if index < len(quantities) else "").strip()

            if not center_code and not sample_raw:
                continue

            try:
                center = Center.objects.using("default").get(code=center_code)
                sample_code = int(sample_raw)
                can_capacity = int(capacity_raw)
                cans = int(cans_raw)
                quantity = Decimal(quantity_raw)

                entry = WeighmentEntry(
                    date=date_value,
                    shift=shift,
                    source=source,
                    center_code=center.code,
                    center_name=center.name,
                    route_code=center.route_code,
                    milk_type=milk_type,
                    sample_code=sample_code,
                    can_capacity=can_capacity,
                    cans=cans,
                    quantity=quantity,
                )
                entry.full_clean()
                entry.save(using="default")
                saved += 1

            except Center.DoesNotExist:
                messages.error(request, f"Row {index + 1}: Invalid center.")
                return redirect("dashboard")
            except (ValueError, InvalidOperation):
                messages.error(request, f"Row {index + 1}: Invalid numeric value.")
                return redirect("dashboard")
            except ValidationError as exc:
                messages.error(request, f"Row {index + 1}: {exc}")
                return redirect("dashboard")
            except IntegrityError:
                messages.error(
                    request,
                    f"Row {index + 1}: This sample is already saved for this center/date/shift.",
                )
                return redirect("dashboard")

        if saved:
            messages.success(request, f"{saved} row(s) saved locally.")
        else:
            messages.warning(request, "No rows were saved.")
        return redirect("dashboard")

    return render(
        request,
        "weighing/dashboard.html",
        {
            "centers": centers,
            "today": today.isoformat(),
            "current_shift": _current_shift(),
            "mode": settings.WEIGHING_MODE,
        },
    )


@require_GET
def read_weight(request):
    requested_port = (request.GET.get("port") or settings.WEIGHING_PORT).strip()
    mode = (request.GET.get("mode") or settings.WEIGHING_MODE).lower()

    if mode == "real":
        result = SerialWeightReader().read(
            port=requested_port,
            baud=settings.WEIGHING_BAUD,
        )
    else:
        result = DemoWeightReader().read()

    payload = {
        "ok": result.ok,
        "status": result.status,
        "weight": result.weight,
        "port": result.port,
        "raw": result.raw,
    }
    if result.error:
        payload["error"] = result.error
    return JsonResponse(payload)


@require_GET
def last_sample(request):
    date_value = request.GET.get("date")
    shift = (request.GET.get("shift") or "AM").upper()

    qs = WeighmentEntry.objects.using("default").filter(date=date_value, shift=shift)

    last = qs.order_by("-id").values_list("sample_code", flat=True).first()
    total_cans = sum(qs.values_list("cans", flat=True))

    return JsonResponse({
        "sample_code": last or "",
        "total_cans": total_cans,
    })


def records(request):
    local_rows = WeighmentEntry.objects.using("default").all()[:200]

    try:
        server_rows = WeighmentEntry.objects.using("server").all()[:200]
        server_error = ""
    except Exception as exc:
        server_rows = []
        server_error = str(exc)

    return render(
        request,
        "weighing/records.html",
        {
            "local_rows": local_rows,
            "server_rows": server_rows,
            "server_error": server_error,
        },
    )


def sync_view(request):
    if request.method == "POST":
        result = sync_local_to_server()

        if result["ok"]:
            messages.success(
                request,
                f"Successfully pushed {result['pushed']} sample(s) and deleted {result['deleted']} local row(s).",
            )
        else:
            messages.error(request, f"Server sync failed: {result['error']}")
        return redirect("sync")

    ok, error = server_available()
    pending_count = WeighmentEntry.objects.using("default").count()

    try:
        server_count = WeighmentEntry.objects.using("server").count()
    except Exception:
        server_count = 0

    return render(
        request,
        "weighing/sync.html",
        {
            "server_ok": ok,
            "server_error": error,
            "pending_count": pending_count,
            "server_count": server_count,
        },
    )


@require_GET
def server_status(request):
    ok, error = server_available()
    return JsonResponse({
        "ok": ok,
        "status": "CONNECTED" if ok else "DOWN",
        "error": error,
    })
