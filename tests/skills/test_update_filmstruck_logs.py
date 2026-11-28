"""Exercise the portable launcher and documented scratch workflow without TMDB."""

import csv
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
LAUNCHER = ROOT / ".agents/skills/update-filmstruck-logs/scripts/filmstruck"


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="filmstruck-launcher-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.executable = self.root / "tool folder" / "fake filmstruck"
        self.executable.parent.mkdir()
        self.executable.write_text(
            f"#!{sys.executable}\n"
            "import json, os, sys\n"
            "print(json.dumps({'args': sys.argv[1:], 'cwd': os.getcwd(), "
            "'key': os.environ.get('TMDB_API_KEY'), 'term': os.environ.get('TERM')}))\n"
            "sys.exit(int(os.environ.get('FAKE_EXIT', '0')))\n"
        )
        self.executable.chmod(0o755)
        self.env = dict(os.environ, FILMSTRUCK_BIN=str(self.executable))
        # Use synthetic credentials only; never forward a real key into test output.
        self.env["TMDB_API_KEY"] = "synthetic-test-key"

    def launch(self, *args, **kwargs):
        return subprocess.run(
            [str(LAUNCHER), *args], cwd=self.root, env=self.env,
            text=True, capture_output=True, **kwargs
        )

    def test_preserves_arguments_environment_and_working_directory(self):
        self.env["TERM"] = "dumb"
        args = ["add", "--title", "Title, with spaces", "--companions", "", "$(literal)"]
        result = self.launch(*args, check=True)
        payload = json.loads(result.stdout)
        self.assertEqual(args, payload["args"])
        self.assertEqual(self.root.resolve(), Path(payload["cwd"]).resolve())
        self.assertEqual("synthetic-test-key", payload["key"])
        self.assertEqual("dumb", payload["term"])

    def test_uses_path_when_no_override_is_given(self):
        del self.env["FILMSTRUCK_BIN"]
        (self.root / "filmstruck").symlink_to(self.executable)
        self.env["PATH"] = str(self.root)
        self.assertEqual(["--help"], json.loads(self.launch("--help", check=True).stdout)["args"])

    def test_does_not_source_shell_profile(self):
        # HOME is scoped to the subprocess, to simulate a different user's shell.
        self.env["HOME"] = str(self.root)
        marker = self.root / "profile-was-sourced"
        (self.root / ".zshrc").write_text(f"touch {shlex.quote(str(marker))}\n")
        self.launch("--help", check=True)
        self.assertFalse(marker.exists())

    def test_missing_executable_is_actionable(self):
        self.env["FILMSTRUCK_BIN"] = str(self.root / "not-installed")
        result = self.launch("--help")
        self.assertEqual(127, result.returncode)
        self.assertIn("PATH or FILMSTRUCK_BIN", result.stderr)

    def test_does_not_evaluate_executable_as_a_shell_command(self):
        marker = self.root / "should-not-exist"
        self.env["FILMSTRUCK_BIN"] = f"{self.executable}; touch {marker}"
        self.assertEqual(127, self.launch().returncode)
        self.assertFalse(marker.exists())

    def test_propagates_exit_status(self):
        self.env["FAKE_EXIT"] = "23"
        self.assertEqual(23, self.launch().returncode)


class ScratchWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dll = os.environ.get("FILMSTRUCK_TEST_DLL")
        if not dll:
            raise unittest.SkipTest("Run make skill-test for compiled CLI scratch checks")
        cls.dll = Path(dll).resolve()
        if not cls.dll.is_file():
            raise RuntimeError(f"Compiled CLI not found: {cls.dll}")
        cls.dotnet = shutil.which("dotnet")
        if not cls.dotnet:
            raise RuntimeError("dotnet is required for the scratch workflow checks")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="filmstruck-scratch-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "data").mkdir()
        (self.root / "filmstruck.json").write_text(
            json.dumps({"username": "preview", "siteTitle": "Poster review"})
        )
        (self.root / "data/log.csv").write_text("date,title,location,companions,tmdbId\n")
        self.shim = self.root / "source-cli"
        self.shim.write_text(
            f"#!/bin/sh\nexec {shlex.quote(self.dotnet)} {shlex.quote(str(self.dll))} \"$@\"\n"
        )
        self.shim.chmod(0o755)
        self.env = dict(os.environ, FILMSTRUCK_BIN=str(self.shim), TMDB_API_KEY="")

    def run_cli(self, *args, check=True):
        return subprocess.run(
            [str(LAUNCHER), *args], cwd=self.root, env=self.env, check=check,
            text=True, capture_output=True, timeout=30,
        )

    def read_csv(self, name):
        with (self.root / "data" / name).open(newline="") as stream:
            return list(csv.DictReader(stream))

    def test_sequential_adds_keep_existing_watches_and_build_title_cards(self):
        # A cached linked record ensures offline adds preserve poster and runtime data.
        (self.root / "data/films.csv").write_text(
            "tmdbId,title,director,releaseYear,language,posterPath,runtimeMinutes\n"
            "42,Cached Film,Example Director,2000,en,/cached.jpg,90\n"
        )
        (self.root / "data/log.csv").write_text(
            "date,title,location,companions,tmdbId\n"
            "1/1/2024,Cached Film,Home,,42\n"
        )
        baseline = self.read_csv("log.csv")[0]
        for title, companions in [("First, Short", "Guest One,Guest Two"), ("Second Short", "")]:
            self.run_cli("add", "--no-tmdb", "--title", title, "--date", "1/2/2024",
                         "--location", "Screening Room", "--companions", companions)

        rows = self.read_csv("log.csv")
        self.assertEqual(["Cached Film", "First, Short", "Second Short"], [r["title"] for r in rows])
        self.assertEqual(baseline, rows[0])
        self.assertEqual(["Guest One,Guest Two", ""], [r["companions"] for r in rows[1:]])
        self.assertEqual(["", ""], [r["tmdbId"] for r in rows[1:]])
        cached = self.read_csv("films.csv")[0]
        self.assertEqual("90", cached["runtimeMinutes"])
        self.assertEqual("/cached.jpg", cached["posterPath"])

        self.run_cli("calculate")
        self.assertGreater(len(self.read_csv("stats.csv")), 0)
        self.run_cli("build")
        html = (self.root / "index.html").read_text()
        # Check emitted data, not source spelling: JS renders one card per watch.
        match = re.search(r"const FILMS = (\[.*?\]);", html)
        self.assertIsNotNone(match, "build must emit the watch data for the grid")
        data = json.loads(match.group(1))
        self.assertEqual([r["title"] for r in rows], [f["title"] for f in data])
        self.assertEqual(["", ""], [f["posterPath"] for f in data[1:]])
        self.assertTrue((self.root / "favicon.png").is_file())

    def test_invalid_input_stops_before_any_data_write(self):
        before = (self.root / "data/log.csv").read_bytes()
        result = self.run_cli("add", "--no-tmdb", "--title", "Not Written",
                              "--date", "invalid", check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual(before, (self.root / "data/log.csv").read_bytes())
        self.assertFalse((self.root / "data/films.csv").exists())
        self.assertFalse((self.root / "data/stats.csv").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
