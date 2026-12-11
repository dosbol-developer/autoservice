import io
import os
import time
import pandas as pd
from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import render, get_object_or_404

from .models import Repair
from .forms import UploadCSVForm
from . import analytics, charts, cleaning, services


def get_charts_dir():
    """Графиктер сақталатын қалта жолын қайтарады және жоқ болса құрады."""
    charts_dir = getattr(
        settings,
        "CHARTS_DIR",
        os.path.join(settings.BASE_DIR, "repairs", "static", "repairs", "charts"),
    )
    os.makedirs(charts_dir, exist_ok=True)
    return charts_dir


def chart_paths(files):
    """Файл аттарын {% static %} үшін 'repairs/charts/...' жолдарына айналдырады."""
    return {key: f"repairs/charts/{name}" for key, name in files.items()}


def home(request):
    """Басты бет — автосервистің жиынтық басқару панелі (Dashboard)."""
    repairs = Repair.objects.all()
    df = services.get_repairs_dataframe()
    files = charts.build_all(df, get_charts_dir())

    total_revenue = repairs.exclude(status="CANCELLED").aggregate(Sum("cost"))["cost__sum"] or 0

    context = {
        "total_repairs": repairs.count(),
        "total_revenue": total_revenue,
        "in_progress": repairs.filter(status="IN_PROGRESS").count(),
        "unique_cars": repairs.order_by().values("car_code").distinct().count(),
        "latest": repairs[:5],
        "charts": chart_paths(files),
        "stamp": int(time.time()),
        "long_table": analytics.to_table(
            analytics.long_repairs(df, min_hours=8.0, n=5),
            {
                "car_code": "Көлік коды",
                "service_label": "Қызмет түрі",
                "status_label": "Мәртебесі",
                "hours": "Уақыт (сағ)",
                "cost": "Құны (₸)",
            },
        ),
    }
    return render(request, "repairs/home.html", context)


def repair_list(request):
    """Барлық жөндеу жазбаларының тізімі (сүзгілеу және беттерге бөлу)."""
    repairs_qs = Repair.objects.all()

    service_type = request.GET.get("service_type")
    status = request.GET.get("status")

    if service_type:
        repairs_qs = repairs_qs.filter(service_type=service_type)
    if status:
        repairs_qs = repairs_qs.filter(status=status)

    paginator = Paginator(repairs_qs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "selected_service": service_type,
        "selected_status": status,
    }
    return render(request, "repairs/repair_list.html", context)


def repair_detail(request, pk):
    """Бір жөндеу жазбасының толық ақпарат беті."""
    repair = get_object_or_404(Repair, pk=pk)
    return render(request, "repairs/repair_detail.html", {"repair": repair})


def analytics_page(request):
    """Pandas арқылы қызмет түрлері бойынша түсім, ұзақ жөндеулер және апта күні жүктемесін талдау беті."""
    df = services.get_repairs_dataframe()

    context = {
        "stats": analytics.summary(df),
        "service_table": analytics.to_table(
            analytics.revenue_by_service(df),
            {
                "service_type": "Код",
                "label": "Қызмет түрі",
                "count": "Саны",
                "total_cost": "Түсім (₸)",
                "avg_hours": "Орт. сағат",
                "share": "Үлесі (%)",
            },
        ),
        "weekday_table": analytics.to_table(
            analytics.by_weekday(df),
            {
                "weekday": "Апта күні",
                "count": "Көлік саны",
                "total_hours": "Жалпы сағат",
            },
        ),
        "status_table": analytics.to_table(
            analytics.by_status(df),
            {
                "status": "Код",
                "label": "Мәртебесі",
                "count": "Саны",
                "share": "Үлесі (%)",
            },
        ),
        "long_table": analytics.to_table(
            analytics.long_repairs(df, min_hours=8.0, n=15),
            {
                "car_code": "Көлік коды",
                "service_label": "Қызмет түрі",
                "status_label": "Мәртебесі",
                "hours": "Уақыт (сағ)",
                "cost": "Құны (₸)",
                "accepted_str": "Қабылданған уақыты",
            },
        ),
    }
    return render(request, "repairs/analytics.html", context)


def charts_page(request):
    """Matplotlib графиктерін PNG форматында көрсету беті."""
    df = services.get_repairs_dataframe()
    files = charts.build_all(df, get_charts_dir())

    context = {
        "charts": chart_paths(files),
        "stamp": int(time.time()),
    }
    return render(request, "repairs/charts.html", context)


def upload(request):
    """CSV файл жүктеу және тазалап базаға сақтау беті."""
    report = None

    if request.method == "POST":
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data["csv_file"]
            clear_existing = form.cleaned_data.get("clear_existing", False)

            try:
                raw_df = pd.read_csv(file, dtype=str, keep_default_na=False)
                clean_df, report = cleaning.clean_repairs_df(raw_df)

                if clear_existing:
                    Repair.objects.all().delete()

                existing_codes = set(Repair.objects.values_list("car_code", flat=True))
                clean_df = clean_df[~clean_df["car_code"].isin(existing_codes)]

                services.import_repairs_df(clean_df)
                report["saved"] = len(clean_df)

                messages.success(
                    request,
                    f"Сәтті жүктелді! Жаңадан қосылғаны: {len(clean_df)}, Барлық таза жол: {report['valid']}",
                )
            except Exception as e:
                messages.error(request, f"Қате пайда болды: {e}")
    else:
        form = UploadCSVForm()

    return render(request, "repairs/upload.html", {"form": form, "report": report})

def about(request):
    """Жоба туралы ақпарат беті."""
    return render(request, "repairs/about.html")