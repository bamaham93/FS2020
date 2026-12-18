import tempfile
import unittest
import uuid
from pathlib import Path

from .consumer import due_messages, handle, wire


class PilotPersistenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "pilot.sqlite"
        self.mid = str(uuid.uuid4())

    def echo(self, text):
        return wire("message", id=self.mid, type="pilot.echo", payload={"text": text})

    def test_duplicate_ack_does_not_duplicate_result(self):
        message = self.echo("dummy test")
        self.assertEqual(handle(self.db, message), [wire("ack", ref=self.mid)])
        self.assertEqual(handle(self.db, message), [wire("ack", ref=self.mid)])
        result, = due_messages(self.db)
        self.assertEqual(result["payload"], {"ref": self.mid, "text": "dummy test"})
        self.assertEqual(due_messages(self.db), [])
        self.assertEqual(handle(self.db, self.echo("different dummy test")),
                         [wire("reject", ref=self.mid, code="conflicting_id")])
        handle(self.db, wire("ack", ref=result["id"]))
        self.assertEqual(due_messages(self.db), [])
        with self.subTest("replay after result acknowledgment"):
            self.assertEqual(handle(self.db, message), [wire("ack", ref=self.mid)])
            self.assertEqual(due_messages(self.db), [])

    def test_unknown_type_has_no_side_effect(self):
        message = wire("message", id=self.mid, type="not_supported", payload={})
        self.assertEqual(handle(self.db, message),
                         [wire("reject", ref=self.mid, code="unsupported_type")])
        self.assertEqual(due_messages(self.db), [])
