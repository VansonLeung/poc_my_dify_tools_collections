import logging
import selectors
import subprocess
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

SHELL_PATH = "/bin/zsh"
MAX_BYTES_STREAMED = 512 * 1024  # Prevent unbounded output


class ToolParameters(BaseModel):
    command: str = Field(..., min_length=1)
    stream: bool = Field(default=False)


class RunShellTool(Tool):
    """Run shell commands on macOS and stream the output."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        params = ToolParameters(**tool_parameters)
        command = params.command.strip()
        if not command:
            yield self.create_text_message("No command provided.")
            return

        yield self.create_text_message(f"Executing via {SHELL_PATH}: {command}")

        try:
            process = subprocess.Popen(
                [SHELL_PATH, "-c", command],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                encoding="utf-8",
                errors="replace",
            )
        except FileNotFoundError as exc:
            error_msg = f"Shell path {SHELL_PATH} not found: {exc}"
            logger.error(error_msg)
            yield self.create_text_message(error_msg)
            return
        except Exception as exc:  # pragma: no cover - defensive guard
            error_msg = f"Failed to start command: {exc}"
            logger.exception(error_msg)
            yield self.create_text_message(error_msg)
            return

        streamed_bytes = 0
        selector = selectors.DefaultSelector()
        if process.stdout:
            selector.register(process.stdout, selectors.EVENT_READ, data="stdout")
        if process.stderr:
            selector.register(process.stderr, selectors.EVENT_READ, data="stderr")

        limit_reached = False
        try:
            while selector.get_map():
                for key, _ in selector.select():
                    source = key.data
                    stream = key.fileobj
                    line = stream.readline()
                    if line == "":
                        selector.unregister(stream)
                        continue

                    streamed_bytes += len(line.encode("utf-8", errors="ignore"))
                    if streamed_bytes > MAX_BYTES_STREAMED:
                        yield self.create_text_message(
                            "Output truncated after reaching streaming limit."
                        )
                        process.kill()
                        limit_reached = True
                        break

                    cleaned = line.rstrip("\n")
                    display = cleaned if cleaned else "(blank line)"
                    prefix = "[stderr] " if source == "stderr" else ""
                    yield self.create_text_message(f"{prefix}{display}")

                    if params.stream:
                        yield self.create_stream_variable_message(source, cleaned)

                if limit_reached:
                    break
        finally:
            selector.close()

        return_code = process.wait()
        if return_code == 0:
            yield self.create_text_message("Command finished with exit code 0.")
        else:
            yield self.create_text_message(
                f"Command finished with exit code {return_code}."
            )
