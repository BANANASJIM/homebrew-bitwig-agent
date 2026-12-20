#!/bin/bash
# Run directly from Finder or with /bin/bash on macOS.
set -euo pipefail

fail() {
    printf 'Bitwig Agent: %s\n' "$*" >&2
    exit 1
}

[[ $# == 0 || ( $# == 1 && ${1-} == --check ) ]] || fail "Usage: Install.command [--check]"
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] || fail "Use an Apple Silicon Mac in native mode."
os_version=$(sw_vers -productVersion) || fail "Could not read the macOS version."
major=${os_version%%.*}
[[ $major =~ ^[0-9]+$ && $major -ge 14 ]] || fail "macOS 14 or later is required."
[[ $EUID != 0 && ${HOME-} == /* && $HOME != / && -d $HOME ]] || fail "Run from your normal macOS account."

# Finder can start Terminal without Homebrew on PATH.
brew=${HOMEBREW_PREFIX:-/opt/homebrew}/bin/brew
[[ $brew != /usr/local/bin/brew ]] || brew=/opt/homebrew/bin/brew
if [[ ! -x $brew ]]; then
    brew=$(type -P brew || true)
fi
[[ $brew == /* && $brew != /usr/local/bin/brew && -f $brew && -x $brew ]] ||
    fail "Install Apple Silicon Homebrew from https://brew.sh/ and run this again."
if [[ ${1-} == --check ]]; then
    printf 'Apple Silicon, macOS %s, Homebrew found at %s\n' "$os_version" "$brew"
    exit 0
fi

formula=bananasjim/bitwig-agent/bitwig-agent
printf 'Installing or updating %s with Homebrew…\n' "$formula"
"$brew" install "$formula" || fail "Homebrew installation failed. Check its output above."
prefix=$("$brew" --prefix --installed "$formula") || fail "Homebrew could not locate the installation."
[[ $prefix == /* && $prefix != / ]] || fail "Invalid Homebrew formula prefix."
cli="$prefix/bin/bitwig-agent"
installer="$prefix/bin/bitwig-agent-install"
python="$prefix/libexec/bin/python"
bundle="$prefix/share/bitwig-agent/BitwigAgent.bwextension"
directory="$HOME/Documents/Bitwig Studio/Extensions"
target="$directory/BitwigAgent.bwextension"

unset PYTHONHOME PYTHONPATH
"$cli" --help >/dev/null || fail "The Homebrew CLI could not start."
installed=$("$installer" --version) || fail "The controller installer could not start."
version=${installed##* }
[[ -x $python ]] || fail "The Homebrew package is missing its Python environment."

# The existing installer handles atomic copies and backups. Check the pair before asking it to write.
"$python" -IB - "$bundle" "$target" "$version" <<'PY'
import filecmp
import re
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def release(path):
    try:
        with ZipFile(path) as archive:
            properties = archive.read("bitwig-agent-build.properties").decode().splitlines()
        (version,) = [line[8:] for line in properties if line.startswith("version=")]
        # Published releases use X.Y.Z. Treat a local build of the same release as a conflict.
        match = re.fullmatch(r"([0-9]+)\.([0-9]+)\.([0-9]+)(?:\+[A-Za-z0-9.-]+)?", version)
        if not match:
            raise ValueError
        return version, tuple(map(int, match.groups()))
    except (BadZipFile, KeyError, OSError, ValueError, RuntimeError):
        sys.exit(f"Cannot verify {path}. Check the controller manually.")


bundle, target = map(Path, sys.argv[1:3])
version, candidate = release(bundle)
if version != sys.argv[3]:
    sys.exit("The Homebrew client and bundled controller versions differ. Check the installation.")
if target.parent.is_symlink() or target.is_symlink() or (target.exists() and not target.is_file()):
    sys.exit(f"Cannot replace a link or special file at {target}.")
if target.exists() and not filecmp.cmp(bundle, target, shallow=False) and release(target)[1] >= candidate:
    sys.exit(f"Keeping a newer or different build at {target}. Review it before installing manually.")
PY

"$installer" --extension "$bundle" --destination "$directory" || fail "Controller installation failed."
cmp -s "$bundle" "$target" || fail "Could not verify the copied controller."
printf '\nBitwig Agent %s and its matching controller are installed.\n' "$version"
printf '%s\n' "Restart Bitwig Studio. On first use, open Settings → Controllers → Add controller" \
    "and choose Bitwig Agent → Local API bridge. Open a disposable project and run"
printf '  %q status --detail=full\n\n' "$cli"
printf '%s\n' "For MCP, paste the following JSON into your client configuration."
"$installer" --mcp-config || fail "The controller is installed, but MCP configuration could not be printed."
