"""Shared helpers: each check_* function in a test module becomes a unittest case with its own temp folder."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools/bin"
sys.path.insert(0, str(ROOT / "server"))


def cases(namespace):
    class Cases(unittest.TestCase):
        pass

    for name, fn in list(namespace.items()):
        if name.startswith("check_"):
            def run_case(self, fn=fn):
                with tempfile.TemporaryDirectory() as d:
                    fn(Path(d))
            setattr(Cases, "test_" + name[6:], run_case)
    return Cases


def git_repo(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "a.ts").write_text("export const title = 'Old title'\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "init"], check=True)
    return tmp_path


def run(tool, args, cwd, **env):
    return subprocess.run([sys.executable, str(TOOLS / tool), *args], cwd=cwd, capture_output=True, text=True,
                          env={**os.environ, "INKLING_WORKDIR": str(cwd), **env})
