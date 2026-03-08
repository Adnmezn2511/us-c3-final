import unittest
from unittest.mock import patch

from app.itRWR_controller import run_itRWR_multipatient


class TestItRWRController(unittest.TestCase):
    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_calls_run_itRWR_for_each_patient(self, mock_run_itRWR):
        """
        Test run_itRWR_multipatient behavior.
        - Ensures run_itRWR is called once per patient.
        - Ensures each call receives the expected arguments.
        - Ensures the returned dictionary maps each patient to its corresponding figure.
        """
        log_zip_dir = "/tmp/log_zip"
        input_zip_path = "/tmp/input.zip"
        result_dir = "/tmp/result"
        dico_patient_seeds = {
            "BR664F": ["GENE1", "GENE2"],
            "BR101A": ["GENE3"],
        }
        nb_iterations = 5
        nb_nodes_per_layer = 10
        restart = 0.7
        user = "test_user"

        fig_br664f = object()
        fig_br101a = object()
        mock_run_itRWR.side_effect = [fig_br664f, fig_br101a]

        result = run_itRWR_multipatient(
            log_zip_dir=log_zip_dir,
            input_zip_path=input_zip_path,
            result_dir=result_dir,
            dico_patient_seeds=dico_patient_seeds,
            nb_iterations=nb_iterations,
            nb_nodes_per_layer=nb_nodes_per_layer,
            restart=restart,
            user=user,
        )

        self.assertEqual(mock_run_itRWR.call_count, 2)

        mock_run_itRWR.assert_any_call(
            log_zip_dir,
            input_zip_path,
            result_dir,
            ["GENE1", "GENE2"],
            nb_iterations,
            nb_nodes_per_layer,
            restart,
            user,
            "patient_BR664F",
        )
        mock_run_itRWR.assert_any_call(
            log_zip_dir,
            input_zip_path,
            result_dir,
            ["GENE3"],
            nb_iterations,
            nb_nodes_per_layer,
            restart,
            user,
            "patient_BR101A",
        )

        self.assertEqual(
            result,
            {
                "BR664F": fig_br664f,
                "BR101A": fig_br101a,
            },
        )

    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_skips_empty_seed_patients(self, mock_run_itRWR):
        """
        Mixed test for run_itRWR_multipatient.
        - Ensures patients with empty seed lists are skipped.
        - Ensures processing continues for patients with non-empty seed lists.
        """
        mock_run_itRWR.return_value = object()
        result = run_itRWR_multipatient(
            log_zip_dir="/tmp/log_zip",
            input_zip_path="/tmp/input.zip",
            result_dir="/tmp/result",
            dico_patient_seeds={"BR664F": [], "BR101A": ["GENE3"]},
            nb_iterations=5,
            nb_nodes_per_layer=10,
            restart=0.7,
            user="test_user",
        )

        self.assertEqual(mock_run_itRWR.call_count, 1)
        self.assertIn("BR101A", result)
        self.assertNotIn("BR664F", result)

    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_raises_when_all_patients_have_empty_seeds(self, mock_run_itRWR):
        """
        Negative test for run_itRWR_multipatient.
        - Ensures a ValueError is raised if no patient has any seeds.
        """
        with self.assertRaises(ValueError) as exc:
            run_itRWR_multipatient(
                log_zip_dir="/tmp/log_zip",
                input_zip_path="/tmp/input.zip",
                result_dir="/tmp/result",
                dico_patient_seeds={"BR664F": [], "BR101A": []},
                nb_iterations=5,
                nb_nodes_per_layer=10,
                restart=0.7,
                user="test_user",
            )

        self.assertEqual(str(exc.exception), "No patients with seeds provided.")
        mock_run_itRWR.assert_not_called()

    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_raises_when_no_patient_provided(self, mock_run_itRWR):
        """
        Negative test for run_itRWR_multipatient.
        - Ensures a ValueError is raised when no patient dictionary is provided.
        """
        with self.assertRaises(ValueError) as exc:
            run_itRWR_multipatient(
                log_zip_dir="/tmp/log_zip",
                input_zip_path="/tmp/input.zip",
                result_dir="/tmp/result",
                dico_patient_seeds={},
                nb_iterations=5,
                nb_nodes_per_layer=10,
                restart=0.7,
                user="test_user",
            )

        self.assertEqual(str(exc.exception), "No patient seeds provided.")
        mock_run_itRWR.assert_not_called()


if __name__ == "__main__":
    unittest.main()
