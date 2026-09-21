"""Verify search controls reach Tavily without leaking between research runs."""
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
import main
from scan_research import perform_search


class SearchSettingsTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.previous_cwd = os.getcwd()
        os.chdir(self.workspace.name)
        self.addCleanup(os.chdir, self.previous_cwd)
        self.addCleanup(self.workspace.cleanup)
        self.api = TestClient(main.app)
        self.addCleanup(self.api.close)

    def test_request_settings_reach_tavily(self):
        client = Mock()
        client.search.return_value = {'results': [{'url': 'https://nebius.com', 'raw_content': 'Source text'}]}

        async def research(session_key, prompt, model_config=None, search_settings=None):
            perform_search(client, prompt, 'instances/artifacts.jsonl', search_settings)
            yield {'type': 'error', 'description': 'Test complete'}

        with patch('main.real_research', research):
            response = self.api.post('/api/research', json={'prompt': 'Research Nebius', 'tavily': {
                'search_depth': 'advanced', 'max_results': 3, 'time_range': 'month',
                'include_domains': [' NEBIUS.COM ', 'nebius.com'],
                'exclude_domains': ['reddit.com'],
            }})
        self.assertEqual(response.status_code, 200)
        client.search.assert_called_once_with('Research Nebius', include_raw_content=True,
            search_depth='advanced', max_results=3, time_range='month',
            include_domains=['nebius.com'], exclude_domains=['reddit.com'])

    def test_invalid_settings_rejected_before_research(self):
        cases = [{'search_depth': 'invalid'}, {'max_results': 0}, {'max_results': 21},
                 {'time_range': 'decade'}, {'include_domains': ['https://nebius.com/path']},
                 {'include_domains': ['not a domain']},
                 {'include_domains': ['nebius.com'], 'exclude_domains': ['nebius.com']},
                 {'include_domains': ['a.com'] * 21}, {'include_answer': True}]
        with patch('main.real_research') as research:
            for settings in cases:
                with self.subTest(settings=settings):
                    response = self.api.post('/api/research', json={'prompt': 'Research Nebius', 'tavily': settings})
                    self.assertEqual(response.status_code, 422)
        research.assert_not_called()

    def test_omitted_settings_keep_existing_sdk_defaults(self):
        client = Mock()
        client.search.return_value = {'results': []}
        perform_search(client, 'test', 'instances/artifacts.jsonl')
        client.search.assert_called_once_with('test', include_raw_content=True)

    def test_runs_keep_independent_filters(self):
        a = main.ResearchRequest(prompt='A', tavily={'include_domains': ['nebius.com']})
        b = main.ResearchRequest(prompt='B', tavily={'exclude_domains': ['reddit.com']})
        client = Mock()
        client.search.return_value = {'results': []}
        for request in (a, b, a):
            perform_search(client, request.prompt, 'instances/artifacts.jsonl', request.tavily)
        calls = client.search.call_args_list
        self.assertEqual(calls[0].kwargs['include_domains'], ['nebius.com'])
        self.assertEqual(calls[1].kwargs['include_domains'], [])
        self.assertEqual(calls[2].kwargs['exclude_domains'], [])
        self.assertNotIn('time_range', calls[0].kwargs)
