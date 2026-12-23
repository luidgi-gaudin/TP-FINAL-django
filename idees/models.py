from django.conf import settings
from django.db import models

# Partie A : les modèles Idee et Vote


class Idee(models.Model):
    class Statut(models.TextChoices):
        proposee = "proposee", "Proposée"
        retenue = "retenue", "Retenue"
        ecartee = "ecartee", "Écartée"

    titre = models.CharField(max_length=120)
    description = models.TextField()
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="idees",
    )
    creee_le = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(choices=Statut.choices,default=Statut.proposee)

    class Meta:
        db_table = "idees"
        permissions = [("moderer_idee", "Peut modérer une idée")]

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
                name="unique_vote_par_idee_et_votant",
            )
        ]