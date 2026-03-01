import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import plotly.graph_objects as go


class TestRunItRWR(unittest.TestCase):

    def _make_mock_fig(self):
        fig = MagicMock()
        fig.to_dict.return_value = {"data": [], "layout": {}}
        return fig

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_returns_figure(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        from app.itRWR_controller import run_itRWR

        mock_cp = MagicMock()
        mock_cp_cls.return_value = mock_cp

        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (MagicMock(), ["layer1"])
        mock_mg_cls.return_value = mock_mg

        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv

        mock_get_layer_names.return_value = {"1": "Genes"}

        mock_record = MagicMock()
        mock_record.id = 42
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            result = run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneA"],
                nb_iterations=1,
                nb_nodes_per_layer=5,
                restart=0.7,
                user="alice",
                title="Test"
            )

        self.assertEqual(result, mock_fig)

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_saves_to_db(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        from app.itRWR_controller import run_itRWR

        mock_cp_cls.return_value = MagicMock()
        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (MagicMock(), [])
        mock_mg_cls.return_value = mock_mg
        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv
        mock_get_layer_names.return_value = {}
        mock_record = MagicMock()
        mock_record.id = 7
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneB"],
                nb_iterations=2,
                nb_nodes_per_layer=10,
                restart=0.5,
                user="bob",
                title="Titre"
            )

        mock_gh.objects.create.assert_called_once()
        call_kwargs = mock_gh.objects.create.call_args[1]
        self.assertEqual(call_kwargs["user"], "bob")
        self.assertEqual(call_kwargs["title"], "Titre")
        self.assertIn("Iterations", call_kwargs["parameters"])

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_creates_zip(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        from app.itRWR_controller import run_itRWR

        mock_cp_cls.return_value = MagicMock()
        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (MagicMock(), [])
        mock_mg_cls.return_value = mock_mg
        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv
        mock_get_layer_names.return_value = {}
        mock_record = MagicMock()
        mock_record.id = 3
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneC"],
                nb_iterations=1,
                nb_nodes_per_layer=5,
                restart=0.7,
                user="u",
                title="t"
            )

        mock_create_zip.assert_called_once()


if __name__ == "__main__":
    unittest.main()