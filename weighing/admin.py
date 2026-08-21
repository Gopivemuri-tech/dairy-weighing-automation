from django.contrib import admin
from .models import Center, WeighmentEntry

@admin.register(Center)
class CenterAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "route_code")
    search_fields = ("code", "name", "route_code")

@admin.register(WeighmentEntry)
class WeighmentEntryAdmin(admin.ModelAdmin):
    list_display = (
        "date", "shift", "center_code", "sample_code",
        "milk_type", "cans", "can_capacity", "quantity",
    )
    list_filter = ("date", "shift", "milk_type", "source")
    search_fields = ("center_code", "center_name", "sample_code")
