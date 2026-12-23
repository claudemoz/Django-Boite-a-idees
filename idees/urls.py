from django.urls import path

from . import views

app_name = "idees"

# Partie C : la route "proposer", à ajouter
urlpatterns = [
    path("", views.liste, name="liste"),
    path("idees/<int:pk>/", views.detail, name="detail"),
    path("idees/<int:pk>/voter/", views.voter, name="voter"),
    path("moderation/", views.moderation, name="moderation"),
    path("idees/<int:pk>/statut/", views.statut, name="statut"),
]
