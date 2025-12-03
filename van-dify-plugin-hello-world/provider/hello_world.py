from typing import Any

from dify_plugin import ToolProvider


class HelloWorldProvider(ToolProvider):
    """Basic provider with no external credentials to validate."""

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:  # noqa: D401
        return
