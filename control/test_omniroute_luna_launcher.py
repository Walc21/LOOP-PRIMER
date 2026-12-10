"""Exercise the operational launcher with a fictitious absolute .env and no network."""

import os
from pathlib import Path
import subprocess
import tempfile
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]
OPERATIONAL_ENV = "'/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env'"
FIXTURE_KEY = "fictitious-luna-transport-key"


class LunaLauncherTests(TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="luna-launcher-")
        self.addCleanup(directory.cleanup)
        base = Path(directory.name)
        self.worktree = base / "isolated worktree"
        self.unrelated_cwd = base / "other directory"
        self.unrelated_cwd.mkdir()
        self.env_file = base / "operational checkout" / ".env"
        self.env_file.parent.mkdir()
        self.marker = base / "loads"
        self.runner_marker = base / "runner"
        self.launcher = self.worktree / "bin/run-omniroute-luna.sh"
        self.launcher.parent.mkdir(parents=True)
        original = (ROOT / "bin" / self.launcher.name).read_text()
        self.assertEqual(original.count(OPERATIONAL_ENV), 1)
        self.launcher.write_text(original.replace(OPERATIONAL_ENV, "'" + str(self.env_file) + "'"))
        (self.worktree / ".env").write_text("OMNIROUTE_API_KEY=checkout-decoy\n")
        (self.unrelated_cwd / ".env").write_text("OMNIROUTE_API_KEY=cwd-decoy\n")
        interpreter = self.worktree / ".venv/bin/python"
        interpreter.parent.mkdir(parents=True)
        interpreter.write_text('#!/bin/sh\nexec /bin/bash "$@"\n')
        interpreter.chmod(0o700)
        scripts = self.worktree / "scripts"
        scripts.mkdir()
        (scripts / "amkl_gateway_isolation.py").write_text(
            '[[ "$1" == -- && "$OMNIROUTE_API_KEY" == "$EXPECTED_KEY" ]] || exit 9\n'
            'shift\n"$@"\n'
        )
        (scripts / "local_loopback_full_cycle.py").write_text(
            '[[ "$OMNIROUTE_API_KEY" == "$EXPECTED_KEY" ]] || exit 10\n'
            'printf "%s\\n" "$@" > "$RUNNER_MARKER"\n'
        )

    def run_launcher(self):
        return subprocess.run(
            ["bash", "-x", self.launcher, "inspect-luna", "--inference-config", "file with spaces.yaml"],
            cwd=self.unrelated_cwd, env={**os.environ, "EXPECTED_KEY": FIXTURE_KEY,
                                      "OMNIROUTE_API_KEY": "stale-decoy", "LOADS": str(self.marker),
                                      "RUNNER_MARKER": str(self.runner_marker)},
            capture_output=True, text=True, check=False,
        )

    def test_sources_once_and_subprocesses_inherit_key_from_operational_checkout(self):
        self.env_file.write_text(
            'OMNIROUTE_API_KEY=' + FIXTURE_KEY + '\nprintf "loaded\\n" >> "$LOADS"\n'
            'printf "%s\\n" "$OMNIROUTE_API_KEY"\n'
        )
        result = self.run_launcher()
        self.assertNotIn(FIXTURE_KEY, result.stdout + result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.marker.read_text().splitlines(), ["loaded"])
        self.assertEqual(self.runner_marker.read_text().splitlines(),
                         ["inspect-luna", "--inference-config", "file with spaces.yaml"])

    def test_existing_file_without_key_blocks_even_with_stale_env_or_worktree_dotenv(self):
        self.env_file.write_text("# fictitious file without the key\n")
        result = self.run_launcher()
        self.assertEqual(result.returncode, 1)
        self.assertIn("OMNIROUTE_API_KEY indisponível", result.stderr)
        self.assertFalse(self.runner_marker.exists())

    def test_unavailable_operational_file_blocks_runner(self):
        result = self.run_launcher()
        self.assertEqual(result.returncode, 1)
        self.assertIn("não foi possível carregar", result.stderr)
        self.assertFalse(self.runner_marker.exists())
