# Bitwig Agent for Homebrew

Install [Bitwig Agent](https://github.com/BANANASJIM/bitwig-agent) on an Apple Silicon Mac. The formula includes the CLI, MCP server, audio and harmony analysis, and a matching controller extension.

Bitwig Agent is an independent community project. Bitwig does not sponsor or endorse it. This tap is maintained by the project.

## Quick install

Use [Homebrew](https://brew.sh/) on **macOS 14 or later**. Homebrew installs Python 3.13 as a dependency. Private features target **Bitwig Studio 6.1.10** on macOS with best-effort support.

1. [Download the tap ZIP](https://github.com/BANANASJIM/homebrew-bitwig-agent/archive/refs/heads/main.zip) and extract it. Review [Install.command](Install.command) and the [formula](Formula/bitwig-agent.rb).
2. Double-click **Install.command** in Finder if macOS allows it. From a local checkout you can also run `/bin/bash Install.command` in Terminal. The optional `--check` flag only checks the platform, account and Homebrew executable.
3. Restart Bitwig. The first time, open **Settings → Controllers → Add controller → Bitwig Agent → Local API bridge**. Open a disposable project and run the status command printed by the installer. For MCP, paste the printed JSON into your client.

The script uses [Homebrew’s fully qualified install command](https://docs.brew.sh/Tap-Trust) to trust this formula, install or update Bitwig Agent and copy the matching controller into your Bitwig Extensions folder. It checks the copy and leaves your MCP settings unchanged. Run it again after upgrades. It stops if the existing controller is newer, unrecognized or a different build of the same version.

This script is unsigned. If [macOS blocks it](https://support.apple.com/en-us/102445) or the file does not open, keep your security settings and use the manual steps below.

## Manual install

Review the [formula](Formula/bitwig-agent.rb) first. Using its full name grants [trust](https://docs.brew.sh/Tap-Trust) to this formula only.

```sh
brew install bananasjim/bitwig-agent/bitwig-agent
```

<details>
<summary>Tap and grant trust explicitly</summary>

```sh
brew tap bananasjim/bitwig-agent
brew trust --formula bananasjim/bitwig-agent/bitwig-agent
brew install bananasjim/bitwig-agent/bitwig-agent
```

</details>

## Connect to Bitwig

Homebrew keeps the controller in its own installation directory. Copy it as your normal macOS user. If `type -a` shows a pipx or uv command first on PATH, use the Homebrew paths below to keep the CLI and controller versions together.

```sh
type -a bitwig-agent
prefix="$(brew --prefix bananasjim/bitwig-agent/bitwig-agent)"
"$prefix/bin/bitwig-agent-install" --extension "$prefix/share/bitwig-agent/BitwigAgent.bwextension"
```

Restart Bitwig. Open **Settings → Controllers → Add controller → Bitwig Agent → Local API bridge**. No MIDI ports are required. Open a disposable project and check the connection.

```sh
"$prefix/bin/bitwig-agent" status --detail=full
```

For MCP, copy the JSON printed by the following command into your client's configuration.

```sh
"$prefix/bin/bitwig-agent-install" --mcp-config
```

Live audio capture and Grid probes require **macOS 14.2 or later**, Xcode or Command Line Tools with a 14.2+ SDK, and one active stereo Bitwig audio engine. See the [audio setup guide](https://bananasjim.github.io/bitwig-agent/install/#macos) for recording permissions.

## Upgrade

```sh
brew update
brew upgrade bananasjim/bitwig-agent/bitwig-agent
```

Repeat the [controller copy and connection check](#connect-to-bitwig) after each upgrade. The installer backs up a replaced controller. Refresh the MCP configuration if the Python path changed.

## Contribute

[Report a packaging issue](https://github.com/BANANASJIM/homebrew-bitwig-agent/issues) or see the [Bitwig Agent contribution guide](https://github.com/BANANASJIM/bitwig-agent/blob/main/CONTRIBUTING.md). [`.github/workflows/update.yml`](.github/workflows/update.yml) refreshes, tests on Apple Silicon and commits `Formula/bitwig-agent.rb` automatically from published [upstream releases](https://github.com/BANANASJIM/bitwig-agent/releases). The [MIT license](LICENSE) covers the tap.
