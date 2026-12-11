from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("repairs/", views.repair_list, name="repair_list"),
    path("repairs/<int:pk>/", views.repair_detail, name="repair_detail"),
    path("analytics/", views.analytics_page, name="analytics"),
    path("charts/", views.charts_page, name="charts"),
    path("upload/", views.upload, name="upload"),
    path("about/", views.about, name="about"),
]