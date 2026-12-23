from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Idee, Vote


def idees_avec_votes():
    """Les idées, avec leur auteur et leur nombre de votes, en une requête."""
    return Idee.objects.select_related("auteur").annotate(nb_votes=Count("votes"))


def liste(request):
    idees = (
        idees_avec_votes()
        .exclude(statut=Idee.Statut.ECARTEE)
        .order_by("-nb_votes", "-creee_le")
    )
    return render(request, "idees/liste.html", {"idees": idees})


def detail(request, pk):
    idee = get_object_or_404(idees_avec_votes(), pk=pk)
    return render(request, "idees/detail.html", {"idee": idee})


# Partie C : proposer une idée


@require_POST
@login_required
def voter(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    if idee.auteur == request.user:
        raise PermissionDenied("On ne vote pas pour sa propre idée.")
    _, nouveau = Vote.objects.get_or_create(idee=idee, votant=request.user)
    if nouveau:
        messages.success(request, "Votre vote est enregistré.")
    else:
        messages.warning(request, "Vous avez déjà voté pour cette idée.")
    return redirect("idees:detail", pk=idee.pk)


# Partie E : la modération
