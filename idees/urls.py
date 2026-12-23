from django.urls import path

from . import views

app_name = "idees"

# Parties B à E : les routes, avec les noms donnés dans l'énoncé
urlpatterns = [
    path("", views.liste, name="liste"),
    path("idees/<int:numero>/", views.detail, name="detail"),
    path("idees/<int:numero>/statut/", views.changer_statut, name="changer_statut"),
    path("idees/nouvelle/", views.nouvelle, name="proposer"),
    path("idees/<int:numero>/voter/", views.voter, name="voter"),
    path("moderation/", views.moderation, name="moderation"),
]
