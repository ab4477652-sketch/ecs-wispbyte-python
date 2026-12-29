# ECS Wispbyte Python

A small Python startup project that automatically downloads, installs/updates, and launches the Electro Commander (ECS) device agent on a Wispbyte Python server.

## Requirements

- Wispbyte Python server with Python 3.11 or newer.
- Outbound HTTPS access.
- A writable persistent home directory.
- The Wispbyte console must allow interactive input for first-time pairing.

## Setup

1. Create a Wispbyte server using the **Python 3.11+** runtime.
2. Upload or clone this repository into the server.
3. Set the server startup file to `main.py` (or run `python main.py`).
4. Start the server.
5. On first launch, ECS will download its current agent archive from the official ECS server, install it into the server's Python environment, and start the agent.
6. Complete the ECS pairing prompts in the Wispbyte console. Choose a new device or restore an existing three-digit device ID as appropriate.
7. Keep the server running. Wispbyte will supervise the foreground Python process.

The launcher uses the official ECS archive endpoint:
`https://electro-commander.onrender.com/download/agent.tar.gz`

It does not contain or request a pre-generated device credential. ECS performs its normal pairing flow and saves its device-scoped credential under the configured persistent directory.

## Configuration

Set these as Wispbyte environment variables if you need to override defaults:

| Variable | Default | Purpose |
|---|---|---|
| `ECS_SERVER_URL` | `wss://electro-commander.onrender.com/ws/device` | ECS device WebSocket endpoint |
| `ECS_AGENT_ARCHIVE_URL` | `https://electro-commander.onrender.com/download/agent.tar.gz` | Agent source archive |
| `ECS_CONFIG_DIR` | `~/.config/electro-commander` | Persistent registration and credential directory |

Do not publish `registration.json`, `registration.backup.json`, or any device credential.

## Updating

The startup script downloads the currently deployed ECS agent archive and runs pip upgrade on every server start. Restarting the Wispbyte server therefore checks for and installs the current deployed agent version before launching it.

## Troubleshooting

- **Python version error:** change the Wispbyte runtime to Python 3.11 or newer.
- **Archive download error:** check outbound HTTPS and the ECS server health.
- **Pairing prompt not accepting input:** use the Wispbyte live console; first-time pairing needs interactive stdin.
- **Registration not retained:** ensure the configured `ECS_CONFIG_DIR` is on persistent Wispbyte storage.
- **Agent exits:** inspect the Wispbyte console output for the ECS error.

## Files

- `main.py`: Wispbyte startup entry point.
- `startup.py`: downloads, safely extracts, installs and launches ECS.
- `requirements.txt`: intentionally minimal; ECS dependencies are installed from the official agent package.

This repository is a deployment helper. It does not replace the main Electro Commander repository.
