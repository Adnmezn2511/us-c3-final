from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient  
from history.models import GraphHistory

class GraphHistoryDetailAPITest(TestCase):
    """
    Tests sur l'endpoint GET /api/graph-histories/<id>/
    Vérifie la récupération d'un graphe unique par son ID.
    """

    def setUp(self):
        self.client = APIClient()
        # Graphe simple avec paramètres multi-seeds (cas patient multiplex)
        self.g = GraphHistory.objects.create(
            title="Graphe Patient A",
            user="docteur1",
            graph_json={"data": [{"type": "scatter"}], "layout": {"title": "test"}},
            parameters={"Seeds": ["GeneA", "GeneB"], "Iterations": 3, "Restart (%)": 0.7}
        )


    def test_detail_id_valide_retourne_200(self):
        """Un ID valide retourne un statut 200."""
        response = self.client.get(f"/api/graph-histories/{self.g.id}/")
        self.assertEqual(response.status_code, 200)


    def test_detail_id_invalide_retourne_404(self):
        """Un ID inexistant retourne un statut 404."""
        response = self.client.get("/api/graph-histories/99999/")
        self.assertEqual(response.status_code, 404)


    def test_detail_contient_champs_requis(self):
        """La réponse contient tous les champs attendus par le frontend."""
        response = self.client.get(f"/api/graph-histories/{self.g.id}/")
        data = response.json()
        for field in ["id", "user", "title", "created_at", "graph_json", "parameters"]:
            self.assertIn(field, data)


    def test_detail_graph_json_correct(self):
        """Le graph_json retourné correspond bien à celui stocké en base."""
        response = self.client.get(f"/api/graph-histories/{self.g.id}/")
        data = response.json()
        self.assertEqual(data["graph_json"], self.g.graph_json)


    def test_detail_parameters_multi_seeds(self):
        """
        Cas d'usage B2 : un graphe généré avec plusieurs seeds (multi-patients)
        doit avoir ses paramètres correctement retournés.
        """
        response = self.client.get(f"/api/graph-histories/{self.g.id}/")
        data = response.json()
        self.assertIn("Seeds", data["parameters"])
        self.assertIsInstance(data["parameters"]["Seeds"], list)
        self.assertEqual(len(data["parameters"]["Seeds"]), 2)


    def test_detail_titre_correct(self):
        """Le titre retourné correspond au graphe demandé."""
        response = self.client.get(f"/api/graph-histories/{self.g.id}/")
        data = response.json()
        self.assertEqual(data["title"], "Graphe Patient A")
