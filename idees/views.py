from django.db.models import Count
from django.shortcuts import get_object_or_404, render

from .models import Idee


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


# Parties C à E : les vues
