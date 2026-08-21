from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("read-weight/", views.read_weight, name="read_weight"),
    path("last-sample/", views.last_sample, name="last_sample"),
    path("records/", views.records, name="records"),
    path("sync/", views.sync_view, name="sync"),
    path("server-status/", views.server_status, name="server_status"),
]
