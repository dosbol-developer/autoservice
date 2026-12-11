import pandas as pd
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Repair
from . import cleaning, services, analytics


class AutoServiceTests(TestCase):
    def setUp(self):
        Repair.objects.create(
            car_code="CAR-101",
            service_type="ENGINE",
            status="COMPLETED",
            accepted_at=timezone.now(),
            hours=12.0,
            cost=95000,
        )

    def test_cleaning_invalid_rows(self):
        """CSV тазарту кезінде қате жолдар мен дубликаттардың сүзілуін тексереді."""
        raw = pd.DataFrame([
            {"car_code": "CAR-201", "service_type": "engine", "status": "completed", "accepted_at": "2026-12-10 10:00:00", "hours": "6.0", "cost": "50000"},
            {"car_code": "CAR-201", "service_type": "engine", "status": "completed", "accepted_at": "2026-12-10 10:00:00", "hours": "6.0", "cost": "50000"},
            {"car_code": "", "service_type": "CHASSIS", "status": "ACCEPTED", "accepted_at": "2026-12-10 11:00:00", "hours": "3.0", "cost": "25000"},
            {"car_code": "CAR-203", "service_type": "UNKNOWN", "status": "ACCEPTED", "accepted_at": "2026-12-10 12:00:00", "hours": "2.0", "cost": "15000"},
            {"car_code": "CAR-204", "service_type": "OIL_CHANGE", "status": "COMPLETED", "accepted_at": "2026-12-10 13:00:00", "hours": "-1.5", "cost": "10000"},
            {"car_code": "CAR-205", "service_type": "BODYWORK", "status": "IN_PROGRESS", "accepted_at": "bad-date", "hours": "10.0", "cost": "70000"},
        ])
        clean_df, report = cleaning.clean_repairs_df(raw)
        self.assertEqual(report["valid"], 1)
        self.assertEqual(report["duplicates"], 1)
        self.assertEqual(report["empty_fields"], 1)
        self.assertEqual(report["invalid_choices"], 1)
        self.assertEqual(report["invalid_numbers"], 1)
        self.assertEqual(report["invalid_timestamps"], 1)
        self.assertEqual(len(clean_df), 1)

    def test_pages_and_analytics(self):
        """Негізгі беттердің ашылуын және Pandas талдау нәтижелерін тексереді."""
        df = services.get_repairs_dataframe()
        stats = analytics.summary(df)
        self.assertEqual(stats["total"], 1)
        self.assertEqual(stats["revenue"], 95000.0)

        for url_name in ("home", "repair_list", "analytics", "charts", "upload", "about"):
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200)