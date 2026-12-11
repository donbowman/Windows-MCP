"""Printer tool — printers, drivers, ports and queues."""

from __future__ import annotations

import logging

from fastmcp import Context
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from windows_mcp.infrastructure import with_analytics

from windows_mcp.printer import service
from windows_mcp.printer.api import PrinterError

logger = logging.getLogger(__name__)

DESCRIPTION = (
    "Manage printers and their queues. Keywords: printer, printing, spooler, driver, port, "
    'print queue, print job. mode="list" shows each printer with driver, port and status; '
    'mode="info" details one; mode="jobs" lists its queue and mode="job" cancels, pauses, '
    'resumes or restarts one by job_id; mode="drivers" and mode="ports" list the values '
    'mode="add" accepts. mode="add" needs name, driver and port; mode="modify" changes '
    'comment, location or port; mode="delete" removes a printer by exact name; '
    'mode="default" shows or sets the default printer. Adding, deleting and modifying need '
    "an administrator; driver installation is not supported."
)


def register(mcp, *, get_desktop, get_analytics):
    @mcp.tool(
        name="Printer",
        description=DESCRIPTION,
        annotations=ToolAnnotations(
            title="Printer",
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=False,
            openWorldHint=False,
        ),
    )
    @with_analytics(get_analytics(), "Printer-Tool")
    def printer_tool(
        mode: str = "list",
        name: str = "",
        driver: str = "",
        port: str = "",
        comment: str | None = None,
        location: str | None = None,
        job_id: int = 0,
        action: str = "",
        max: int = 50,
        ctx: Context = None,
    ) -> str:
        try:
            return service.run(
                mode=mode,
                name=name,
                driver=driver,
                port=port,
                comment=comment,
                location=location,
                job_id=job_id,
                action=action,
                max_jobs=max,
            )
        except PrinterError as exc:
            raise ToolError(str(exc)) from exc
        except ValueError as exc:
            raise ToolError(str(exc)) from exc
        except OSError as exc:  # pragma: no cover - only when winspool is unavailable
            logger.warning("Printer support unavailable", exc_info=True)
            raise ToolError(f"Printer support is unavailable on this system: {exc}") from exc
