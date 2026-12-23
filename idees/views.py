import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import IdeeForm
from .models import Idee, Vote

journal = logging.getLogger("idees")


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


@login_required
def proposer(request):
    if request.method == "POST":
        form = IdeeForm(request.POST)
        if form.is_valid():
            idee = form.save(commit=False)
            idee.auteur = request.user
            idee.save()
            messages.success(request, "Votre idée est enregistrée.")
            return redirect("idees:detail", pk=idee.pk)
    else:
        form = IdeeForm()
    return render(request, "idees/formulaire.html", {"form": form})


@require_POST
@login_required
def voter(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    if idee.auteur_id == request.user.pk:
        raise PermissionDenied("On ne vote pas pour sa propre idée.")
    _, nouveau = Vote.objects.get_or_create(idee=idee, votant=request.user)
    if nouveau:
        messages.success(request, "Votre vote est enregistré.")
    else:
        messages.warning(request, "Vous avez déjà voté pour cette idée.")
    return redirect("idees:detail", pk=idee.pk)


@permission_required("idees.moderer_idee", raise_exception=True)
def moderation(request):
    idees = idees_avec_votes().filter(statut=Idee.Statut.PROPOSEE).order_by("creee_le")
    return render(request, "idees/moderation.html", {"idees": idees})


@require_POST
@permission_required("idees.moderer_idee", raise_exception=True)
def statut(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    nouveau = request.POST.get("statut")
    if nouveau not in (Idee.Statut.RETENUE, Idee.Statut.ECARTEE):
        return HttpResponseBadRequest("Statut inconnu.")
    idee.statut = nouveau
    idee.save(update_fields=["statut"])
    journal.info(
        "%s a passé l'idée %s au statut %s",
        request.user.username,
        idee.pk,
        nouveau,
    )
    messages.success(request, f"« {idee.titre} » : {idee.get_statut_display()}.")
    return redirect("idees:moderation")
