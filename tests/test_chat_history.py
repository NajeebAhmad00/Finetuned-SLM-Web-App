import importlib
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('GROQ_API_KEY', 'test-key')

from app.schemas.chat import ChatRequest
from app.services import model_service

chat_api = importlib.import_module('app.api.chat')


class HistoryTests(unittest.TestCase):
    def sent_messages(self, history=None, text='What is my name?'):
        result = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content='Alex'))]
        )
        with patch.object(
            model_service.client.chat.completions, 'create', return_value=result
        ) as create:
            self.assertEqual(model_service.generate_response(text, history), 'Alex')
        return create.call_args.kwargs['messages']

    def test_previous_turns_are_sent_in_order(self):
        history = [
            {'role': 'user', 'content': 'My name is Alex.'},
            {'role': 'assistant', 'content': 'Hello, Alex!'},
        ]
        messages = self.sent_messages(history)
        self.assertEqual(messages[0]['role'], 'system')
        self.assertEqual(messages[1:-1], history)
        self.assertEqual(messages[-1], {
            'role': 'user', 'content': 'What is my name?'
        })
        self.assertEqual(len(history), 2)

    def test_new_conversation_has_no_previous_context(self):
        self.assertEqual(
            [m['role'] for m in self.sent_messages()], ['system', 'user']
        )

    def test_only_latest_twenty_messages_are_sent(self):
        history = [
            {'role': 'user' if i % 2 == 0 else 'assistant', 'content': str(i)}
            for i in range(24)
        ]
        self.assertEqual(self.sent_messages(history)[1:-1], history[-20:])

    def test_character_budget_keeps_recent_context(self):
        history = [
            {'role': 'user', 'content': 'x' * 12000},
            {'role': 'assistant', 'content': 'Recent reply'},
        ]
        self.assertEqual(self.sent_messages(history)[1:-1], history[-1:])

    def test_current_message_is_preserved_with_oversized_history(self):
        history = [{'role': 'user', 'content': 'x' * 12001}]
        messages = self.sent_messages(history, text='Current message')
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[-1]['content'], 'Current message')

    def test_endpoint_uses_selected_conversation_without_duplicating_input(self):
        rows = [
            (1, 42, 'user', 'My name is Alex.', None),
            (2, 42, 'assistant', 'Hello, Alex!', None),
        ]
        with (
            patch.object(chat_api, 'get_current_user', return_value={'id': 1}),
            patch.object(chat_api, 'get_recent_messages', return_value=rows) as recent,
            patch.object(chat_api, 'add_message') as save,
            patch.object(chat_api, 'generate_response', return_value='Alex') as generate,
        ):
            result = chat_api.chat(
                ChatRequest(message='What is my name?', conversation_id=42),
                SimpleNamespace(),
            )
        recent.assert_called_once_with(42)
        generate.assert_called_once_with('What is my name?', history=[
            {'role': 'user', 'content': 'My name is Alex.'},
            {'role': 'assistant', 'content': 'Hello, Alex!'},
        ])
        self.assertEqual(result, {'response': 'Alex'})
        self.assertEqual(save.call_count, 2)


if __name__ == '__main__':
    unittest.main()
