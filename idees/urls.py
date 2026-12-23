from django.urls import path

from . import views

app_name = "idees"

# Parties C et E : les routes, avec les noms donnés dans l'énoncé
urlpatterns = [
    path("", views.liste, name="liste"),
    path("idees/<int:pk>/", views.detail, name="detail"),
    path("idees/<int:pk>/voter/", views.voter, name="voter"),
]
