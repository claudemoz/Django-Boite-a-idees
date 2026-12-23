"""L'API REST et sa documentation."""

API = "/api/idees/"
SAISIE = {"titre": "Une fontaine à eau", "description": "Près de la cafétéria."}


def test_api_liste_triee_sans_les_ecartees(client, creer):
    creer("Moyenne", votes=1)
    creer("Gagnante", votes=2)
    creer("Hors sujet", votes=3, statut="ecartee")
    idees = client.get(API).json()
    assert [(i["titre"], i["nb_votes"]) for i in idees] == [
        ("Gagnante", 2),
        ("Moyenne", 1),
    ]


def test_api_une_seule_requete_pour_la_liste(client, creer, django_assert_num_queries):
    for n in range(5):
        creer(f"Idée numéro {n}", votes=n % 3)
    with django_assert_num_queries(1):
        client.get(API)


def test_api_lire_une_idee(client, idee):
    donnees = client.get(f"{API}{idee.pk}/").json()
    assert donnees["titre"] == "Un frigo partagé"
    assert donnees["auteur"] == "alice"
    assert client.get(f"{API}{idee.pk + 1}/").status_code == 404


def test_api_proposer_demande_une_connexion(client, db, modeles):
    assert client.post(API, SAISIE).status_code == 403
    assert not modeles.Idee.objects.exists()


def test_api_proposer_ignore_auteur_et_statut(client, alice, bob, modeles):
    client.force_login(alice)
    reponse = client.post(API, SAISIE | {"auteur": "bob", "statut": "retenue"})
    assert reponse.status_code == 201
    assert reponse.json()["nb_votes"] == 0
    idee = modeles.Idee.objects.get()
    assert idee.auteur == alice and idee.statut == "proposee"


def test_api_un_titre_trop_court_est_refuse(client, alice, modeles):
    client.force_login(alice)
    reponse = client.post(API, SAISIE | {"titre": "  Eau "})
    assert reponse.status_code == 400
    assert reponse.json()["titre"] == ["Le titre doit faire au moins 5 caractères."]
    assert not modeles.Idee.objects.exists()


def test_api_on_ne_peut_ni_modifier_ni_supprimer(client, alice, idee):
    client.force_login(alice)
    assert client.delete(f"{API}{idee.pk}/").status_code == 405
    assert client.patch(f"{API}{idee.pk}/").status_code == 405


def test_api_la_documentation(client, db):
    assert client.get("/api/docs/").status_code == 200
    assert 'href="/api/docs/"' in client.get("/").text
    schema = client.get("/api/schema/?format=json").json()
    assert set(schema["paths"][API]) == {"get", "post"}
