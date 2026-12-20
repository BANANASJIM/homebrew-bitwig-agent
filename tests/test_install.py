"""Run Install.command against a disposable HOME and a stand-in Homebrew prefix."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve().parents[1] / "Install.command"
FORMULA = "bananasjim/bitwig-agent/bitwig-agent"


def executable(path, script):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/bash\nset -eu\n" + script + "\n")
    path.chmod(0o755)


def controller(path, version, build="example"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w") as archive:
        archive.writestr("bitwig-agent-build.properties", f"version={version}\nbuild={build}\n")


class Install(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="installer test ")
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        tools = self.tools = home / "tools"
        prefix = home / "brew"
        keg = prefix / "opt/bitwig-agent"
        self.log = home / "calls"
        self.target = home / "Documents/Bitwig Studio/Extensions/BitwigAgent.bwextension"
        self.bundle = keg / "share/bitwig-agent/BitwigAgent.bwextension"
        self.brew = prefix / "bin/brew"
        self.env = {
            "HOME": str(home),
            "PATH": f"{tools}:/usr/bin:/bin",
            "HOMEBREW_PREFIX": str(prefix),
            "PYTHON": sys.executable,
            "ARCH": "arm64",
            "MACOS": "14.0",
        }
        executable(tools / "uname", 'if [[ $1 == -m ]]; then echo "$ARCH"; else echo Darwin; fi')
        executable(tools / "sw_vers", 'echo "$MACOS"')
        executable(tools / "bitwig-agent-install", "exit 77")
        executable(
            self.brew,
            """
echo "$*" >> "$HOME/calls"
if [[ $1 == install ]]; then exit "${FAIL_INSTALL:-0}"; fi
echo "$HOMEBREW_PREFIX/opt/bitwig-agent"
""",
        )
        executable(keg / "libexec/bin/python", 'exec "$PYTHON" "$@"')
        executable(keg / "bin/bitwig-agent", "[[ $1 == --help ]]")
        executable(
            keg / "bin/bitwig-agent-install",
            """
case "$1" in
    --version) echo "bitwig-agent-install 1.0.0" ;;
    --extension)
        [[ $3 == --destination ]]
        mkdir -p "$4"
        cp "$2" "$4"
        if [[ -n ${CORRUPT:-} ]]; then echo bad >> "$4/BitwigAgent.bwextension"; fi ;;
    --mcp-config) echo '{"mcpServers":{}}' ;;
    *) exit 78 ;;
esac
""",
        )
        controller(self.bundle, "1.0.0")

    def invoke(self, *args, success=True):
        result = subprocess.run(
            [str(SCRIPT), *args], check=False, env=self.env, capture_output=True, text=True, timeout=20
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout + result.stderr

    def test_check_and_rejections_do_not_invoke_brew(self):
        self.assertIn(str(self.brew), self.invoke("--check"))
        self.invoke("--bogus", success=False)
        self.env["MACOS"] = "13.6"
        self.invoke(success=False)
        self.env.update(MACOS="14.1", ARCH="x86_64")
        self.invoke(success=False)
        self.env.update(ARCH="arm64", PATH=str(self.tools))
        self.brew.unlink()
        self.assertIn("https://brew.sh/", self.invoke(success=False))
        self.assertFalse(self.log.exists())
        self.assertFalse(self.target.exists())

    def test_non_mac_is_rejected_before_brew(self):
        executable(self.tools / "uname", "echo Linux")
        self.assertIn("Apple Silicon", self.invoke(success=False))
        self.assertFalse(self.log.exists())

    def test_uses_the_selected_prefix_and_updates_an_older_controller(self):
        controller(self.target, "0.9.0+local")
        out = self.invoke()
        self.assertEqual(self.log.read_text().splitlines(), [f"install {FORMULA}", f"--prefix --installed {FORMULA}"])
        self.assertEqual(self.target.read_bytes(), self.bundle.read_bytes())
        self.assertIn("/opt/bitwig-agent/bin/bitwig-agent status --detail=full", out)
        self.assertIn('{"mcpServers":{}}', out)

    def test_preserves_newer_unknown_and_different_builds(self):
        for version in ("1.0.1", "unknown", "1.0.0", "1.0.0+dev"):
            controller(self.target, version, build="different")
            before = self.target.read_bytes()
            self.invoke(success=False)
            self.assertEqual(self.target.read_bytes(), before)
        self.target.unlink()
        self.target.symlink_to(self.bundle)
        self.invoke(success=False)
        self.assertTrue(self.target.is_symlink())

    def test_failed_install_or_mismatched_bundle_never_copies(self):
        self.env["FAIL_INSTALL"] = "2"
        self.invoke(success=False)
        del self.env["FAIL_INSTALL"]
        controller(self.bundle, "0.9.0")
        self.assertIn("versions differ", self.invoke(success=False))
        self.assertFalse(self.target.exists())

    def test_failed_copy_verification_does_not_report_success(self):
        self.env["CORRUPT"] = "1"
        out = self.invoke(success=False)
        self.assertIn("Could not verify", out)
        self.assertNotIn("mcpServers", out)


if __name__ == "__main__":
    unittest.main()
