"""Offline checks for the local Token Factory configuration."""
import importlib
import asyncio
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import httpx
import clients
import items
import scan_research


class ProviderConfigurationTests(unittest.TestCase):
    def test_catalog_uses_verbose_provider_api(self):
        def respond(_client, request, **kwargs):
            self.assertEqual(request.url.params['verbose'], 'true')
            return httpx.Response(200, request=request, json={'object': 'list', 'data': [{
                'id': 'test/chat', 'object': 'model', 'created': 0, 'owned_by': 'system',
                'architecture': {'modality': 'text->text'},
            }]})

        with patch.dict(os.environ, {'NEBIUS_API_KEY': 'test-key'}), patch.object(httpx.Client, 'send', respond):
            catalog = clients.list_nebius_models()
        self.assertEqual(catalog[0]['architecture']['modality'], 'text->text')

    def test_v1_uses_configured_token_factory_endpoint_and_model(self):
        environment = {
            "NEBIUS_API_KEY": "test-nebius-key",
            "NEBIUS_BASE_URL": "https://api.tokenfactory.nebius.com/v1/",
            "NEBIUS_MODEL": "test-model",
            "DEFAULT_MODEL": "nebius-kimi-k2",
        }
        requests = []

        def respond(_client, request, **kwargs):
            requests.append(request)
            return httpx.Response(200, request=request, headers={
                "content-type": "text/event-stream"
            }, content='data: {"choices":[{"index":0,"delta":{"content":"OK"}}]}\n\ndata: [DONE]\n\n')

        try:
            with patch.dict(os.environ, environment):
                importlib.reload(clients)
                with clients.create_lm_client() as client:
                    with patch.object(httpx.Client, "send", respond):
                        result = clients.get_completion(client, [{"role": "user", "content": "Hello"}])
            self.assertEqual(result, "OK")
            self.assertEqual(str(requests[0].url), "https://api.tokenfactory.nebius.com/v1/chat/completions")
            self.assertEqual(json.loads(requests[0].content)["model"], "test-model")
        finally:
            importlib.reload(clients)

    def test_tavily_environment_key_works_without_a_key_file(self):
        with patch.dict(os.environ, {"TAVILY_API_KEY": "test-tavily-key"}):
            with patch("builtins.open", side_effect=FileNotFoundError):
                self.assertEqual(clients.get_api_key("tavily"), "test-tavily-key")

    def test_interleaved_clients_keep_separate_models_and_settings(self):
        baseline = deepcopy(clients.MODEL_CONFIGS)
        settings_a = clients.build_nebius_config('test/model-a', 0.7, 4096, ['temperature', 'top_p'])
        settings_b = clients.build_nebius_config('test/model-b', 1, 8192, [])
        requests = []

        def respond(_client, request, **kwargs):
            requests.append(json.loads(request.content))
            return httpx.Response(200, request=request, headers={'content-type': 'text/event-stream'},
                content='data: {"choices":[{"index":0,"delta":{"content":"OK"}}]}\n\ndata: {"choices":[],"usage":{"total_tokens":1}}\n\ndata: [DONE]\n\n')

        with patch.dict(os.environ, {'NEBIUS_API_KEY': 'test-key'}), \
             clients.create_lm_client(settings_a) as a, clients.create_lm_client(settings_b) as b, \
             patch.object(httpx.Client, 'send', respond):
            for client in (a, b, a):
                self.assertEqual(clients.get_completion(client, [{'role': 'user', 'content': 'Hello'}]), 'OK')
        self.assertEqual([request['model'] for request in requests], ['test/model-a', 'test/model-b', 'test/model-a'])
        self.assertEqual(requests[0]['temperature'], 0.7)
        self.assertEqual(requests[0]['max_tokens'], 4096)
        self.assertEqual(requests[1]['max_tokens'], 8192)
        self.assertNotIn('temperature', requests[1])
        self.assertNotIn('top_p', requests[1])
        self.assertEqual(clients.MODEL_CONFIGS, baseline)

    def test_report_continuation_uses_saved_model(self):
        selected = clients.build_nebius_config('test/original-model', 0.2, 4096, ['temperature'])
        replacement = clients.build_nebius_config('test/new-model', 1, 8192, ['temperature'])
        with tempfile.TemporaryDirectory() as directory:
            artifact = str(Path(directory) / 'research.jsonl')
            report_artifact = str(Path(directory) / 'report.jsonl')
            items.store_items([
                {'type': 'model_configuration', 'configuration': selected},
                {'type': 'task_prompt', 'task_prompt': 'Research Nebius'},
                {'type': 'format_prompt', 'format_prompt': 'Brief report'},
                {'type': 'topic_relevant_segments', 'topic_relevant_segments': {}, 'search_result_urls': []},
                {'type': 'all_results', 'all_results': []},
            ], artifact)
            used = []

            def completion(client, messages):
                used.append(client.research_config['completion_config']['model'])
                return '# Report'

            async def collect():
                return [event async for event in scan_research.do_reporting('test-session', replacement)]

            with patch.dict(os.environ, {'NEBIUS_API_KEY': 'test-key'}), \
                 patch('scan_research.build_research_artifacts_path', return_value=artifact), \
                 patch('scan_research.build_reporting_artifacts_path', return_value=report_artifact), \
                 patch('scan_research.get_completion', side_effect=completion):
                events = asyncio.run(collect())
            self.assertEqual(used, ['test/original-model', 'test/original-model'])
            self.assertEqual(events[-1]['type'], 'report_done')


if __name__ == "__main__":
    unittest.main()
