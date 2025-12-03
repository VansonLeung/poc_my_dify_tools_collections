# Hello World Echo Plugin

This Dify tool plugin echoes whatever text, JSON, or files you pass to it. Use it to validate tool integration paths and multi-format payload handling.

## Usage

1. Install the plugin in your Dify workspace.
2. Invoke the `hello_world_echo` tool with any combination of text, JSON, and files.
3. The tool streams back:
   - A human-readable text summary.
   - The structured JSON payload.
   - A blob containing the serialized payload for downstream processing.

## Development

```bash
python -m main
```

Set `INSTALL_METHOD` and related variables in `.env` if you need remote debugging.
