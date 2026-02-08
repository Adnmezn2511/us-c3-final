import unittest
from unittest.mock import patch
import json
from rest_framework.test import APIRequestFactory
from app.views import multiplex_list, layers_list, unique_nodes, upload_zip, getGraph

# Create a factory for generating mock API requests
factory = APIRequestFactory()

class TestViews(unittest.TestCase):

    @patch('app.views.list_multiplex_networks')
    def test_multiplex_list(self, mock_list):
        """
        Test the 'multiplex_list' view.
        - Mocks the 'list_multiplex_networks' function to simulate the response.
        - Verifies that the view returns a 200 status code.
        - Verifies that the response contains the expected list of multiplex networks.
        """
        mock_list.return_value = ['multiplex1', 'multiplex2']
        request = factory.get('/fake-url/')
        response = multiplex_list(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content), {'multiplexes': ['multiplex1', 'multiplex2']})

    @patch('app.views.list_layers')
    def test_layers_list(self, mock_list):
        """
        Test the 'layers_list' view.
        - Mocks the 'list_layers' function to simulate the response.
        - Verifies that the view returns a 200 status code.
        - Verifies that the response contains the expected list of layers for a given multiplex.
        """
        mock_list.return_value = ['layer1', 'layer2']
        request = factory.get('/fake-url/')
        response = layers_list(request, 'test_multiplex')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content), {'layers': ['layer1', 'layer2']})

    @patch('app.views.list_unique_nodes')
    def test_unique_nodes(self, mock_list):
        """
        Test the 'unique_nodes' view.
        - Mocks the 'list_unique_nodes' function to simulate the response.
        - Verifies that the view returns a 200 status code.
        - Verifies that the response contains the expected list of unique nodes for a given multiplex and layer.
        """
        mock_list.return_value = ['node1', 'node2']
        request = factory.get('/fake-url/')
        response = unique_nodes(request, 'multiplex1', 'layer1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content), {'nodes': ['node1', 'node2']})

    def test_upload_zip_without_file(self):
        """
        Test the 'upload_zip' view when no file is provided in the request.
        - Simulates a POST request without a file.
        - Verifies that the view returns a 400 status code.
        - Verifies that the response contains the expected error message.
        """
        request = factory.post('/fake-url/', {}, format='multipart')
        request.FILES.clear()
        response = upload_zip(request)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.content), {"error": "A file is required"})

if __name__ == '__main__':
    unittest.main()
