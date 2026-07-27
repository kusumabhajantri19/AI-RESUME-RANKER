from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("app/", views.react_home, name="react_home"),
    path("analyze/", views.analyze, name="analyze"),
    path("analyze-api/", views.analyze_api, name="analyze_api"),
    path("download/<str:filename>/", views.download_resume, name="download"),
]