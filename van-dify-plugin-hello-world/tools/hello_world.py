import base64
import json
import logging
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from dify_plugin.file.file import File
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ToolParameters(BaseModel):
    text: str | None = None
    json_data: Any | None = Field(default=None, alias="json")
    files: list[File] | None = None

    class Config:
        populate_by_name = True


class HelloWorldEchoTool(Tool):
    """Echo every supported payload format for debugging workflows."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        params = ToolParameters(**tool_parameters)
        files = params.files or []

        file_echoes: list[dict[str, Any]] = []
        for file in files:
            try:
                encoded_blob = base64.b64encode(file.blob).decode("ascii")
            except Exception:  # pragma: no cover - defensive guard
                logger.exception("Failed to encode file %s", file.filename)
                encoded_blob = ""

            file_echoes.append(
                {
                    "file_name": file.filename,
                    "mime_type": getattr(file, "mime_type", "unknown"),
                    "size_bytes": len(file.blob),
                    "blob_base64": encoded_blob,
                }
            )

        text_lines: list[str] = ["Hello from the echo tool."]
        if params.text:
            text_lines.append(f"Text input: {params.text}")
        else:
            text_lines.append("No text input provided.")

        if params.json_data is not None:
            text_lines.append(f"JSON input: {json.dumps(params.json_data, ensure_ascii=False)}")
        else:
            text_lines.append("No JSON input provided.")

        text_lines.append(f"Files received: {len(file_echoes)}")
        yield self.create_text_message("\n".join(text_lines))

        payload = {
            "text": params.text,
            "json": params.json_data,
            "files": file_echoes,
        }
        yield self.create_json_message(payload)

        blob_bytes = json.dumps(payload, indent=2).encode("utf-8")
        yield self.create_blob_message(
            blob_bytes,
            meta={"mime_type": "application/json"},
        )
