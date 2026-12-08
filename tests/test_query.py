import unittest
from types import SimpleNamespace

from wox_plugin import Context, QueryResponse, QueryResultRestore, RestoreQueryResultRequest

from src.main import MyPlugin


class TestMyPlugin(unittest.IsolatedAsyncioTestCase):
    async def test_query_returns_result_and_action_data(self):
        response = await MyPlugin().query(Context(), SimpleNamespace(search="Hello"))
        self.assertIsInstance(response, QueryResponse)
        result = response.results[0]
        self.assertEqual(result.title, "you typed hello")
        self.assertEqual(result.identity_key, "example:hello")
        self.assertEqual(result.restore, QueryResultRestore(data={"search_term": "hello"}))
        self.assertEqual(result.actions[0].context_data, {"search_term": "hello"})

    async def test_empty_query_omits_restore_and_restore_reconstructs_result(self):
        plugin = MyPlugin()
        empty_response = await plugin.query(Context(), SimpleNamespace(search=""))
        self.assertIsNone(empty_response.results[0].restore)

        restored = await plugin.restore_query_result(
            Context(),
            RestoreQueryResultRequest(identity_key="example:hello", data={"search_term": "hello"}),
        )
        self.assertIsNotNone(restored)
        assert restored is not None
        self.assertEqual(restored.title, "you typed hello")
        self.assertEqual(restored.restore, QueryResultRestore(data={"search_term": "hello"}))

        missing = await plugin.restore_query_result(Context(), RestoreQueryResultRequest(data={}))
        self.assertIsNone(missing)


if __name__ == "__main__":
    unittest.main()
