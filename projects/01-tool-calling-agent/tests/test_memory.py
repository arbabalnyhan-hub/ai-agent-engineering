import tempfile
import unittest
from pathlib import Path

from tool_agent.memory import MemoryStore


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "test-memory.sqlite3"
        self.store = MemoryStore(self.database)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_remembers_and_searches_information(self):
        saved = self.store.remember("I prefer concise technical explanations.", ["preference"])
        results = self.store.search("concise")
        self.assertEqual(results[0]["id"], saved["id"])
        self.assertEqual(results[0]["tags"], ["preference"])

    def test_duplicate_memory_save_returns_existing_record(self):
        first = self.store.remember("ORBIT-7391", ["project"])
        second = self.store.remember("  orbit-7391  ", ["reference"])

        self.assertEqual(second["id"], first["id"])
        self.assertEqual(second["content"], "ORBIT-7391")
        self.assertEqual(second["tags"], ["project", "reference"])
        self.assertEqual(len(self.store.search("ORBIT-7391", limit=20)), 1)

    def test_duplicate_tags_are_not_added_twice(self):
        first = self.store.remember("Unique memory.", ["Project"])
        second = self.store.remember("Unique memory.", ["project", "Important"])

        self.assertEqual(second["id"], first["id"])
        self.assertEqual(second["tags"], ["Project", "Important"])

    def test_rejects_non_list_tags(self):
        with self.assertRaises(ValueError):
            self.store.remember("Valid content.", "")

    def test_memory_survives_store_reinitialization(self):
        self.store.remember("Project uses Python and SQLite.")
        reopened = MemoryStore(self.database)
        self.assertEqual(len(reopened.search("SQLite")), 1)

    def test_updates_existing_memory(self):
        saved = self.store.remember("Old project name.")
        updated = self.store.update(saved["id"], "New project name.")
        self.assertEqual(updated["content"], "New project name.")
        self.assertEqual(self.store.search("Old"), [])

    def test_deletes_existing_memory(self):
        saved = self.store.remember("Delete this item.")
        self.assertTrue(self.store.forget(saved["id"]))
        self.assertFalse(self.store.forget(saved["id"]))
        self.assertEqual(self.store.search("Delete"), [])

    def test_rejects_empty_memory(self):
        with self.assertRaises(ValueError):
            self.store.remember("   ")

    def test_rejects_empty_search(self):
        with self.assertRaises(ValueError):
            self.store.search(" ")

    def test_rejects_invalid_search_limit(self):
        for limit in (0, 21, True, "5"):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    self.store.search("memory", limit)

    def test_update_missing_id_raises_clear_error(self):
        with self.assertRaises(KeyError):
            self.store.update(999, "No such record.")


if __name__ == "__main__":
    unittest.main()
