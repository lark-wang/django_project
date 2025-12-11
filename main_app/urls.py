from django.urls import path
from . import views

urlpatterns = [
    path("", views.careplan_intake_view, name="careplan_intake"),
    path("download/<int:careplan_id>/", views.download_careplan_view, name="download_careplan"),
]
