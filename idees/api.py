"""L'API REST des idées. Sa documentation est servie à l'adresse /api/docs/."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, serializers, viewsets
from rest_framework.routers import SimpleRouter

from .models import Idee
from .views import idees_avec_votes


class IdeeSerializer(serializers.ModelSerializer):
    auteur = serializers.CharField(source="auteur.username", read_only=True)
    # default : une idée tout juste créée n'a pas l'annotation nb_votes.
    nb_votes = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Idee
        fields = [
            "id",
            "titre",
            "description",
            "auteur",
            "statut",
            "creee_le",
            "nb_votes",
        ]
        read_only_fields = ["statut"]
        extra_kwargs = {
            "titre": {
                "min_length": 5,
                "error_messages": {
                    "min_length": "Le titre doit faire au moins 5 caractères."
                },
            }
        }


@extend_schema_view(
    list=extend_schema(
        summary="Lister les idées",
        description="Les idées non écartées, les plus votées d'abord.",
    ),
    retrieve=extend_schema(summary="Lire une idée"),
    create=extend_schema(
        summary="Proposer une idée",
        description="Il faut être connecté : l'auteur est l'utilisateur connecté.",
    ),
)
@extend_schema(tags=["Idées"])
class IdeeViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = idees_avec_votes().order_by("-nb_votes", "-creee_le")
    serializer_class = IdeeSerializer

    def get_queryset(self):
        idees = super().get_queryset()
        if self.action == "list":
            idees = idees.exclude(statut=Idee.Statut.ECARTEE)
        return idees

    def perform_create(self, serializer):
        serializer.save(auteur=self.request.user)


router = SimpleRouter()
router.register("idees", IdeeViewSet, basename="api-idee")
