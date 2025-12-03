# Run Shell (macOS) Plugin

Stream macOS shell output back into your Dify workflows. Provide a command string, and the tool executes it via `/bin/zsh`, emitting every line as a separate text message for real-time monitoring.

## Usage

1. Install the plugin.
2. Invoke the `run_shell_osx_cmd` tool with a shell command.
3. Watch stdout and stderr stream back as Server-Sent Events (text messages).

## Development

```bash
python -m main
```

Use an `.env` file for remote debugging when needed.
