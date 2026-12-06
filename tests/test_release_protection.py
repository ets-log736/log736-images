import os
import pathlib
import stat
import subprocess
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "check-release-tag.sh"


class ReleaseTagProtectionTests(unittest.TestCase):
    def _run_with_stub(self, args: list[str], stub_body: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            stub = pathlib.Path(tmp) / "docker"
            stub.write_text("#!/bin/sh\n" + stub_body, encoding="utf-8")
            stub.chmod(stub.stat().st_mode | stat.S_IXUSR)
            env = dict(os.environ)
            env["CONTAINER_CLI"] = str(stub)
            return subprocess.run(
                [str(SCRIPT), *args],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_allows_unpublished_release_tag(self):
        res = self._run_with_stub(
            ["ghcr.io", "ets-log736", "v4"],
            'echo "no such manifest: $3" >&2\nexit 1\n',
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("not yet published", res.stdout)

    def test_rejects_mutable_latest_tag(self):
        for tag in ("latest", "LATEST"):
            res = self._run_with_stub(["ghcr.io", "ets-log736", tag], "exit 1\n")
            self.assertEqual(res.returncode, 2)
            self.assertIn("mutable release tag", res.stderr)

    def test_rejects_invalid_inputs(self):
        res = self._run_with_stub(["ghcr.io", "ets-log736", "bad/tag"], "exit 1\n")
        self.assertEqual(res.returncode, 2)
        self.assertIn("Invalid", res.stderr)

    def test_rejects_existing_toolchain_tag(self):
        res = self._run_with_stub(
            ["ghcr.io", "ets-log736", "v3"],
            'if printf "%s" "$3" | grep -q "/toolchain:v3$"; then echo "{}" ; exit 0; fi\n'
            'echo "manifest unknown" >&2\nexit 1\n',
        )
        self.assertEqual(res.returncode, 2)
        self.assertIn("Refusing to overwrite existing published release tag", res.stderr)
        self.assertIn("/toolchain:v3", res.stderr)

    def test_rejects_existing_harness_tag(self):
        res = self._run_with_stub(
            ["ghcr.io", "ets-log736", "v3"],
            'if printf "%s" "$3" | grep -q "/harness:v3$"; then echo "{}" ; exit 0; fi\n'
            'echo "manifest unknown" >&2\nexit 1\n',
        )
        self.assertEqual(res.returncode, 2)
        self.assertIn("Refusing to overwrite existing published release tag", res.stderr)
        self.assertIn("/harness:v3", res.stderr)

    def test_fails_closed_on_registry_auth_or_network_error(self):
        res = self._run_with_stub(
            ["ghcr.io", "ets-log736", "v4"],
            'echo "unauthorized: authentication required" >&2\nexit 1\n',
        )
        self.assertEqual(res.returncode, 2)
        self.assertIn("Unable to verify remote tag status", res.stderr)


if __name__ == "__main__":
    unittest.main()
