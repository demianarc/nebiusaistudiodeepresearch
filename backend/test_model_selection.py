"""Model selection API and real SDK request tests, with provider HTTP stubbed."""
import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import main


CATALOG = [
    {"id": "test/model-a", "name": "Model A", "architecture": {"modality": "text->text"},
     "context_length": 32768, "supported_sampling_parameters": ["temperature", "top_p"]},
    {"id": "test/model-b", "name": "Model B", "architecture": {"modality": "text+image->text"},
     "context_length": 65536, "supported_sampling_parameters": []},
    {"id": "test/embed", "name": "Embeddings", "architecture": {"modality": "text->embedding"}},
]


class ModelSelectionTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.previous_cwd = os.getcwd()
        os.chdir(self.workspace.name)
        self.addCleanup(os.chdir, self.previous_cwd)
        self.addCleanup(self.workspace.cleanup)
        self.api = TestClient(main.app)
        self.addCleanup(self.api.close)

    def test_catalog_excludes_embeddings_and_secrets(self):
        with patch("main.list_nebius_models", return_value=CATALOG):
            response = self.api.get('/api/models')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([m['id'] for m in response.json()['models']], ['test/model-a', 'test/model-b'])
        self.assertNotIn('api_key', response.text.lower())

    def test_settings_reach_research_and_reporting(self):
        received = []

        async def research(session_key, prompt, model_config=None, search_settings=None):
            received.append(('research', model_config))
            yield {'type': 'research_completed'}

        async def reporting(session_key, model_config=None):
            received.append(('reporting', model_config))
            yield {'type': 'report_done', 'report': '# Test'}

        with patch('main.list_nebius_models', return_value=CATALOG), \
             patch('main.real_research', research), patch('main.real_reporting', reporting):
            response = self.api.post('/api/research', json={
                'prompt': 'Research Nebius products', 'model': 'test/model-a',
                'temperature': 0.6, 'max_tokens': 4096,
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(received), 2)
        for _, settings in received:
            self.assertIsNotNone(settings)
            self.assertEqual(settings['completion_config']['model'], 'test/model-a')
            self.assertEqual(settings['completion_config']['temperature'], 0.6)
            self.assertEqual(settings['completion_config']['max_tokens'], 4096)

    def test_invalid_model_rejected_before_stream(self):
        with patch('main.list_nebius_models', return_value=CATALOG):
            response = self.api.post('/api/research', json={'prompt': 'Research Nebius', 'model': 'test/embed'})
        self.assertEqual(response.status_code, 400)

    def test_out_of_range_settings_rejected(self):
        for fields in ({'temperature': 3}, {'max_tokens': 0}, {'max_tokens': 999999}):
            with self.subTest(fields=fields):
                response = self.api.post('/api/research', json={'prompt': 'Research Nebius', **fields})
                self.assertEqual(response.status_code, 422)

    def test_catalog_failure_is_actionable_and_does_not_expose_exception(self):
        with patch('main.list_nebius_models', side_effect=RuntimeError('private upstream detail')), \
             self.assertLogs('main', level='ERROR'):
            response = self.api.get('/api/models')
        self.assertEqual(response.status_code, 503)
        self.assertIn('retry', response.json()['detail'])
        self.assertNotIn('private upstream detail', response.text)

    def test_legacy_request_keeps_configured_defaults(self):
        received = []

        async def research(session_key, prompt, model_config=None, search_settings=None):
            received.append(model_config)
            yield {'type': 'error', 'description': 'Test complete'}

        with patch('main.real_research', research), patch('main.list_nebius_models') as catalog:
            response = self.api.post('/api/research', json={'prompt': 'Research Nebius'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(received, [None])
        catalog.assert_not_called()


if __name__ == '__main__':
    unittest.main()
