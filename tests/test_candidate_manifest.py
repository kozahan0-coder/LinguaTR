import tempfile
import unittest
from pathlib import Path

from tools.candidate_manifest import FILES, SUMS, create, verify

SHA = "a" * 40


class CandidateManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in FILES[:-1]:
            (self.root / name).write_bytes(name.encode())

    def test_complete_set(self):
        create(self.root, SHA)
        verify(self.root, SHA)

    def test_wrong_commit(self):
        create(self.root, SHA)
        with self.assertRaises(ValueError):
            verify(self.root, "b" * 40)

    def test_tampered_binary(self):
        create(self.root, SHA)
        (self.root / FILES[0]).write_bytes(b"modified")
        with self.assertRaises(ValueError):
            verify(self.root, SHA)

    def test_missing_binary(self):
        (self.root / FILES[1]).unlink()
        with self.assertRaises(ValueError):
            create(self.root, SHA)

    def test_empty_binary(self):
        (self.root / FILES[1]).write_bytes(b"")
        with self.assertRaises(ValueError):
            create(self.root, SHA)

    def test_extra_file(self):
        create(self.root, SHA)
        (self.root / "extra").write_bytes(b"x")
        with self.assertRaises(ValueError):
            verify(self.root, SHA)

    def test_incomplete_manifest(self):
        create(self.root, SHA)
        (self.root / SUMS).write_bytes((self.root / SUMS).read_bytes().splitlines()[0])
        with self.assertRaises(ValueError):
            verify(self.root, SHA)

    def test_short_sha(self):
        with self.assertRaises(ValueError):
            create(self.root, "abc123")
