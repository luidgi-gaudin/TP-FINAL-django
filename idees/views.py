import logging

# Parties B à E : les vues
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db.models import Count
from django.http import (
    HttpResponseBadRequest,
    HttpResponseForbidden,
    HttpResponseNotAllowed,
)
from django.shortcuts import get_object_or_404, redirect, render

from .models import Idee, Vote

logger = logging.getLogger(__name__)


def liste(request):
    idees = (
        Idee.objects.exclude(statut=Idee.Statut.ecartee)
        .select_related("auteur")
        .annotate(nombre_votes=Count("votes"))
        .order_by("-nombre_votes", "-creee_le")
    )
    return render(request, "idees/liste.html", {"idees": idees})


def detail(request, numero):
    idee = get_object_or_404(
        Idee.objects.select_related("auteur").annotate(nombre_votes=Count("votes")),
        pk=numero,
    )
    return render(request, "idees/detail.html", {"idee": idee})

@login_required
def nouvelle(request):
    if request.method == "POST":
        titre = request.POST.get("titre", "").strip()
        description = request.POST.get("description", "")

        if len(titre) < 5:
            return render(
                request,
                "idees/formulaire.html",
                {
                    "erreur": "Le titre doit faire au moins 5 caractères.",
                    "titre": titre,
                    "description": description,
                },
            )

        idee = Idee.objects.create(
            titre=titre,
            description=description,
            auteur=request.user,
        )
        messages.success(request, "Idée proposée")
        return redirect("idees:detail", numero=idee.pk)

    return render(request, "idees/formulaire.html")

def voter(request, numero):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())

    idee = get_object_or_404(Idee, pk=numero)

    if idee.auteur == request.user:
        return HttpResponseForbidden()

    vote, created = Vote.objects.get_or_create(idee=idee, votant=request.user)
    if created:
        messages.success(request, "vote validé")
    else:
        messages.info(request, "déjà voté")

    return redirect("idees:detail", numero)


def moderation(request):
    if not request.user.has_perm("idees.moderer_idee"):
        return HttpResponseForbidden()
    idees = (
        Idee.objects.filter(statut=Idee.Statut.proposee)
        .select_related("auteur")
        .annotate(nombre_votes=Count("votes"))
    )

    return render(request, "idees/moderation.html", {"idees": idees})


def changer_statut(request, numero):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    if not request.user.has_perm("idees.moderer_idee"):
        return HttpResponseForbidden()

    statut = request.POST.get("statut")
    if statut not in (Idee.Statut.retenue, Idee.Statut.ecartee):
        return HttpResponseBadRequest("Statut invalide")

    idee = get_object_or_404(Idee, pk=numero)
    idee.statut = statut
    idee.save(update_fields=["statut"])
    logger.info(
        "moderation: utilisateur=%s idee=%s statut=%s",
        request.user.username,
        idee.pk,
        statut,
    )
    return redirect("idees:moderation")
