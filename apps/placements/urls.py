from django.urls import path
from . import views

app_name = "placements"

urlpatterns = [
    path("", views.placement_list, name="list"),
    path("<int:pk>/edit/", views.placement_update, name="update"),
]
