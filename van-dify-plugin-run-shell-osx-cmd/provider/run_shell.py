from typing import Any

from dify_plugin import ToolProvider


class RunShellProvider(ToolProvider):
    """Provider stub with no credential requirements."""

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:  # noqa: D401
        return
