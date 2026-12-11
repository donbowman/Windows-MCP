"""EventLog tool — read the Windows event log."""

from __future__ import annotations

import logging

from fastmcp import Context
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from windows_mcp.infrastructure import with_analytics

from windows_mcp.eventlog import service
from windows_mcp.eventlog.api import EventLogError

logger = logging.getLogger(__name__)

DESCRIPTION = (
    'Read the Windows event log. Keywords: event log, logs, event viewer, errors, warnings, '
    'crash, audit, channel, provider. mode="channels" lists channels with record counts; '
    'mode="providers" lists publishers; mode="query" returns a channel\'s events newest first, '
    'one line each; mode="count" returns only how many match. level="error" includes critical '
    "and error. since takes 15m, 2h, 3d or an ISO time; provider, event_id, xpath and name "
    "narrow the result. Messages are truncated to max_chars. Reading the Security channel "
    "needs administrator."
)


def register(mcp, *, get_desktop, get_analytics):
    @mcp.tool(
        name="EventLog",
        description=DESCRIPTION,
        annotations=ToolAnnotations(
            title="EventLog",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    @with_analytics(get_analytics(), "EventLog-Tool")
    def event_log_tool(
        mode: str = "query",
        channel: str = "System",
        level: str = "",
        since: str = "",
        provider: str = "",
        event_id: int = 0,
        xpath: str = "",
        name: str = "",
        max: int = 20,
        max_chars: int = 400,
        ctx: Context = None,
    ) -> str:
        try:
            return service.run(
                mode=mode,
                channel=channel,
                level=level,
                since=since,
                provider=provider,
                event_id=event_id,
                xpath=xpath,
                name=name,
                max_events=max,
                max_chars=max_chars,
            )
        except EventLogError as exc:
            raise ToolError(str(exc)) from exc
        except ValueError as exc:
            raise ToolError(str(exc)) from exc
        except OSError as exc:  # pragma: no cover - only when wevtapi is unavailable
            logger.warning("Event log unavailable", exc_info=True)
            raise ToolError(f"Event log is unavailable on this system: {exc}") from exc
