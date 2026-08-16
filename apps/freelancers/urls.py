from django.urls import path
from . import views

app_name = "freelancers"

urlpatterns = [
    path("", views.freelancer_list, name="list"),
    path("add/", views.freelancer_create, name="create"),
    path("<int:pk>/", views.freelancer_detail, name="detail"),
    path("<int:pk>/edit/", views.freelancer_update, name="update"),
    path("<int:pk>/delete/", views.freelancer_delete, name="delete"),
]
