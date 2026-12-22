import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from persistence import (
    ensure_supabase_table,
    load_json_payload,
    save_json_payload,
)


class FakeConnection:
    def __init__(self, records):
        self.records = records
        self.result = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def execute(self, query, parameters=None):
        if query.lstrip().startswith("SELECT"):
            self.result = (
                (self.records[parameters[0]],)
                if parameters[0] in self.records else None
            )
        elif query.lstrip().startswith("INSERT"):
            self.records[parameters[0]] = json.loads(parameters[1])
        return self

    def fetchone(self):
        return self.result


class PersistenceTests(unittest.TestCase):
    def test_local_json_round_trip(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "teams.json"
            payload = [{"name": "Team One"}]

            save_json_payload(path, payload)
            found, loaded = load_json_payload(path)

            self.assertTrue(found)
            self.assertEqual(loaded, payload)

    def test_supabase_round_trip_and_local_migration(self):
        records = {}
        connections = []

        def connect(*_args, **_kwargs):
            connection = FakeConnection(records)
            connections.append(connection)
            return connection

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "teams.json"
            original = [{"name": "Existing Team"}]
            path.write_text(json.dumps(original), encoding="utf-8")

            with patch("psycopg.connect", side_effect=connect):
                ensure_supabase_table("postgresql://unused")
                found, migrated = load_json_payload(
                    path,
                    database_url="postgresql://unused",
                    storage_key="teams.json"
                )
                self.assertTrue(found)
                self.assertEqual(migrated, original)
                self.assertEqual(records["teams.json"], original)

                updated = [{"name": "Updated Team"}]
                save_json_payload(
                    path,
                    updated,
                    database_url="postgresql://unused",
                    storage_key="teams.json"
                )
                path.write_text(json.dumps(original), encoding="utf-8")
                found, loaded = load_json_payload(
                    path,
                    database_url="postgresql://unused",
                    storage_key="teams.json"
                )

            self.assertTrue(found)
            self.assertEqual(loaded, updated)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), original)
            self.assertGreaterEqual(len(connections), 4)


if __name__ == "__main__":
    unittest.main()
