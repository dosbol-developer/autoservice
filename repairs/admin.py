from django.contrib import admin
from .models import Repair


@admin.action(description="Таңдалған жөндеулерді 'Тексерілді' деп белгілеу")
def mark_as_reviewed(modeladmin, request, queryset):
    """Таңдалған жазбалардың is_reviewed өрісін True мәніне ауыстырады."""
    queryset.update(is_reviewed=True)


@admin.register(Repair)
class RepairAdmin(admin.ModelAdmin):
    list_display = (
        "car_code",
        "service_type",
        "status",
        "hours",
        "cost",
        "is_reviewed",
        "accepted_at",
    )
    list_filter = ("service_type", "status", "is_reviewed")
    search_fields = ("car_code",)
    list_editable = ("is_reviewed",)
    ordering = ("-accepted_at",)
    actions = [mark_as_reviewed]