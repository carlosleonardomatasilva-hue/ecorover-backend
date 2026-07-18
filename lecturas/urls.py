from django.urls import path
from .views import LecturasAPI
urlpatterns = [
    path("lecturas/", LecturasAPI.as_view()),
]