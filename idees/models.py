from django.conf import settings
from django.db import models


class Idee(models.Model):
    class Statut(models.TextChoices):
        PROPOSEE = "proposee", "Proposée"
        RETENUE = "retenue", "Retenue"
        ECARTEE = "ecartee", "Écartée"

    titre = models.CharField(max_length=120)
    description = models.TextField()
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="idees",
    )
    creee_le = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(
        max_length=10,
        choices=Statut.choices,
        default=Statut.PROPOSEE,
    )

    class Meta:
        permissions = [("moderer_idee", "Peut modérer les idées")]

    def __str__(self):
        return self.titre


class Vote(models.Model):
    idee = models.ForeignKey(Idee, on_delete=models.CASCADE, related_name="votes")
    votant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="votes",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["idee", "votant"],
                name="un_vote_par_personne_et_par_idee",
            )
        ]

    def __str__(self):
        return f"{self.votant} vote pour {self.idee}"
