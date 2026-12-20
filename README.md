# Bitwig Agent for Homebrew

Install [Bitwig Agent](https://github.com/BANANASJIM/bitwig-agent) on an Apple Silicon Mac. The formula includes the CLI, MCP server, audio and harmony analysis, and a matching controller extension.

Bitwig Agent is an independent community project. Bitwig does not sponsor or endorse it. This tap is maintained by the project.

## Install

Use [Homebrew](https://brew.sh/) on **macOS 14 or later**. Homebrew installs Python 3.13 as a dependency. Private features target **Bitwig Studio 6.1.10** on macOS with best-effort support.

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

[Report a packaging issue](https://github.com/BANANASJIM/homebrew-bitwig-agent/issues) or see the [Bitwig Agent contribution guide](https://github.com/BANANASJIM/bitwig-agent/blob/main/CONTRIBUTING.md). Generate updates from the [upstream release assets and wheel pins](https://github.com/BANANASJIM/bitwig-agent/tree/main/packaging/homebrew). The [MIT license](LICENSE) covers the tap.
