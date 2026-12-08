import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from tools.portable_skill_archive import write_verified_zip


class PortableArchiveTests(unittest.TestCase):
    def test_stored_bytes_match_existing_format_and_input_order_is_irrelevant(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            expected = root / "original.zip"
            members = [("skill/SKILL.md", b"entry"), ("skill/agents/openai.yaml", b"metadata")]
            with ZipFile(expected, "w") as archive:
                for name, data in sorted(members):
                    info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    info.compress_type = ZIP_STORED
                    archive.writestr(info, data)
            target = root / "candidate.zip"
            count, digest = write_verified_zip(target, reversed(members))
            self.assertEqual(count, 2)
            self.assertEqual(target.read_bytes(), expected.read_bytes())
            self.assertEqual(digest, hashlib.sha256(expected.read_bytes()).hexdigest())

    def test_deflated_mode_and_root_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "candidate.zip"
            members = [("scripts/run.py", b"content"), ("SKILL.md", b"entry")]
            first = write_verified_zip(target, members, compression=ZIP_DEFLATED,
                                       modes={"scripts/run.py": 0o755})
            second = write_verified_zip(target, reversed(members), compression=ZIP_DEFLATED,
                                        modes={"scripts/run.py": 0o755})
            self.assertEqual(first, second)
            with ZipFile(target) as archive:
                self.assertEqual(archive.namelist(), ["SKILL.md", "scripts/run.py"])
                self.assertEqual(archive.getinfo("scripts/run.py").external_attr >> 16, 0o100755)
                self.assertEqual(archive.read("scripts/run.py"), b"content")

    def test_invalid_members_preserve_previous_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "candidate.zip"
            write_verified_zip(target, [("SKILL.md", b"previous")])
            previous = target.read_bytes()
            for members in (
                [("../secret", b"x")], [("C:/secret", b"x")],
                [("a", b"x"), ("A", b"y")],
                [("a/b", b"x"), ("a", b"y")],
                [("x\\y", b"x")], [("x\x00y", b"x")], [],
            ):
                with self.subTest(members=members), self.assertRaises(ValueError):
                    write_verified_zip(target, members)
                self.assertEqual(target.read_bytes(), previous)

    def test_replace_failure_preserves_archive_and_removes_temporary(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "candidate.zip"
            write_verified_zip(target, [("SKILL.md", b"previous")])
            previous = target.read_bytes()
            with patch("tools.portable_skill_archive.os.replace", side_effect=OSError("blocked")):
                with self.assertRaises(OSError):
                    write_verified_zip(target, [("SKILL.md", b"next")])
            self.assertEqual(target.read_bytes(), previous)
            self.assertEqual(list(root.iterdir()), [target])

    def test_tracked_source_adapter_preserves_layout_and_rejects_symlink_parent(self):
        import shutil
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_tools = Path(__file__).resolve().parents[1] / "tools"
            tools = root / "tools"
            tools.mkdir()
            for name in ("portable_skill_archive.py", "package_skill.py"):
                shutil.copyfile(source_tools / name, tools / name)
            skill = root / "skills/astrofinancial-sensemaking"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_bytes(b"entry")
            (skill / "references/example.md").write_bytes(b"tracked")
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "add", "skills"], cwd=root, check=True)
            (skill / "untracked.txt").write_bytes(b"not selected")
            target = root / "skill.zip"
            command = [sys.executable, str(tools / "package_skill.py"), "--output", str(target)]
            subprocess.run(command, cwd=root, check=True, capture_output=True)
            before = target.read_bytes()
            with ZipFile(target) as archive:
                self.assertEqual(archive.namelist(), [
                    "astrofinancial-sensemaking/SKILL.md",
                    "astrofinancial-sensemaking/references/example.md",
                ])
            outside = root / "outside"
            (skill / "references").rename(outside)
            try:
                (skill / "references").symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("host does not permit symlinks")
            result = subprocess.run(command, cwd=root, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(target.read_bytes(), before)
