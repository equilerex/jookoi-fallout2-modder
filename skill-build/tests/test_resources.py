import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2resources as R


def write_dat(path, members):
    payload = bytearray()
    directory = bytearray(struct.pack("<I", len(members)))
    for name, value in members.items():
        raw = value
        packed = zlib.compress(raw)
        compressed = len(packed) < len(raw)
        chunk = packed if compressed else raw
        offset = len(payload)
        payload += chunk
        encoded = name.encode("latin-1")
        directory += struct.pack("<I", len(encoded)) + encoded
        directory += struct.pack("<BIII", int(compressed), len(raw), len(chunk), offset)
    directory_size = len(directory)
    total = len(payload) + directory_size + 8
    path.write_bytes(payload + directory + struct.pack("<II", directory_size, total))


class ResourceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_loose_directory_wins_and_archive_shadow_is_reported(self):
        high = self.root / "loose"
        (high / "Text" / "English").mkdir(parents=True)
        (high / "Text" / "English" / "ONE.MSG").write_bytes(b"loose")
        archive = self.root / "base.dat"
        write_dat(archive, {"text/english/one.msg": b"archive"})
        with R.ResourceResolver([
            {"kind": "directory", "path": str(high), "label": "loose"},
            {"kind": "dat2", "path": str(archive), "label": "base"},
        ]) as resolver:
            result = resolver.resolve("TEXT\\ENGLISH\\one.msg")
        self.assertEqual((result.status, result.content), ("found", b"loose"))
        self.assertEqual(result.winner["layer"], "loose")
        self.assertEqual(result.shadowed[0]["layer"], "base")

    def test_archive_fallback_and_case_insensitive_member(self):
        archive = self.root / "game.dat"
        write_dat(archive, {"Text/English/Example.msg": b"entry"})
        with R.ResourceResolver([{"kind": "dat2", "path": str(archive), "label": "game"}]) as resolver:
            result = resolver.resolve("text/english/example.MSG")
        self.assertEqual(result.status, "found")
        self.assertEqual(result.content, b"entry")

    def test_unreadable_higher_archive_makes_lower_hit_unresolved(self):
        low = self.root / "low.dat"
        write_dat(low, {"a.msg": b"lower"})
        broken = self.root / "broken.dat"
        broken.write_bytes(b"not a dat")
        with R.ResourceResolver([
            {"kind": "dat2", "path": str(broken), "label": "high"},
            {"kind": "dat2", "path": str(low), "label": "low"},
        ]) as resolver:
            result = resolver.resolve("a.msg")
        self.assertEqual(result.status, "unresolved")
        self.assertEqual(result.winner["layer"], "low")

    def test_missing_resource_is_absent_only_when_all_layers_checked(self):
        folder = self.root / "empty"
        folder.mkdir()
        with R.ResourceResolver([{"kind": "directory", "path": str(folder)}]) as resolver:
            self.assertEqual(resolver.resolve("missing.msg").status, "absent")
        with R.ResourceResolver([{"kind": "directory", "path": str(self.root / "gone")}]) as resolver:
            self.assertEqual(resolver.resolve("missing.msg").status, "unresolved")

    def test_ambiguous_case_component_is_unresolved(self):
        folder = self.root / "dir"
        folder.mkdir()
        with R.ResourceResolver([{"kind": "directory", "path": str(folder)}]) as resolver:
            with patch.object(Path, "iterdir", return_value=[SimpleNamespace(name="Text"), SimpleNamespace(name="text")]):
                result = resolver.resolve("text/a.msg")
        self.assertEqual(result.status, "unresolved")
        self.assertIn("ambiguous", result.uncertainties[0]["reason"])

    def test_dot_segments_are_rejected(self):
        with self.assertRaises(R.ResourceError):
            R.normalize_resource_path("../outside.msg")

    def test_invalid_archive_constructor_closes_handle(self):
        bad = self.root / "bad.dat"
        bad.write_bytes(b"bad")
        with self.assertRaises(R.ResourceError):
            R.DatArchive(bad)

    def test_iter_resources_handles_trailing_slash_on_directory_layers(self):
        loose = self.root / "mod"
        (loose / "text" / "english" / "dialog").mkdir(parents=True)
        (loose / "text" / "english_old" / "dialog").mkdir(parents=True)
        (loose / "text" / "english" / "dialog" / "modonly.msg").write_bytes(b"{10}{}{mod}")
        (loose / "text" / "english" / "dialog" / "SHARED.MSG").write_bytes(b"{10}{}{loose}")
        (loose / "text" / "english_old" / "dialog" / "skip.msg").write_bytes(b"{10}{}{skip}")
        archive = self.root / "base.dat"
        write_dat(archive, {
            "text/english/dialog/shared.msg": b"{10}{}{archive}",
            "text/english/dialog/baseonly.msg": b"{10}{}{base}",
        })
        with R.ResourceResolver([
            {"kind": "directory", "path": str(loose), "label": "mod"},
            {"kind": "dat2", "path": str(archive), "label": "base"},
        ]) as resolver:
            items, problems = resolver.iter_resources("text/english/", ".msg")
        self.assertEqual(problems, [])
        by_name = {item.resource.lower(): item for item in items}
        self.assertEqual(set(by_name), {
            "text/english/dialog/modonly.msg",
            "text/english/dialog/shared.msg",
            "text/english/dialog/baseonly.msg",
        })
        self.assertEqual(by_name["text/english/dialog/shared.msg"].winner["layer"], "mod")
        self.assertEqual(by_name["text/english/dialog/modonly.msg"].winner["layer"], "mod")
        self.assertEqual(by_name["text/english/dialog/baseonly.msg"].winner["layer"], "base")


if __name__ == "__main__":
    unittest.main()
