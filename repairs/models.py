from django.db import models
from .constants import SERVICE_TYPE_CHOICES, STATUS_CHOICES


class Repair(models.Model):
    car_code = models.CharField("Көлік коды", max_length=50)
    service_type = models.CharField("Қызмет түрі", max_length=20, choices=SERVICE_TYPE_CHOICES, default="DIAGNOSTICS")
    status = models.CharField("Мәртебесі", max_length=20, choices=STATUS_CHOICES, default="ACCEPTED")
    accepted_at = models.DateTimeField("Қабылданған уақыты")
    hours = models.FloatField("Жұмсалған уақыт (сағ)", default=1.0)
    cost = models.DecimalField("Құны (₸)", max_digits=10, decimal_places=2, default=0)
    is_reviewed = models.BooleanField("Тексерілді", default=False)

    class Meta:
        ordering = ["-accepted_at"]
        verbose_name = "Жөндеу жазбасы"
        verbose_name_plural = "Жөндеу жазбалары"

    def __str__(self):
        return f"{self.car_code} — {self.get_service_type_display()} ({self.get_status_display()})"