"""Share tool — SMB shares and network drive mappings."""

from __future__ import annotations

import logging

from fastmcp import Context
from fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from windows_mcp.desktop.utils import as_bool
from windows_mcp.infrastructure import with_analytics

from windows_mcp.share import service
from windows_mcp.share.api import ShareError

logger = logging.getLogger(__name__)

DESCRIPTION = (
    "Manage SMB shares and mounted network drives. Keywords: share, SMB, UNC, WebDAV, "
    'network drive, mount, map drive. mode="list" shows the local shares with path, kind, '
    'remark and uses; mode="info" details one; mode="add", mode="modify" and mode="delete" '
    'change local shares and need the admin endpoint; mode="mappings" lists mounted drives; '
    'mode="mount" connects an SMB UNC or a WebDAV URL (http:// or https://) to a drive '
    'letter and mode="unmount" disconnects it. Mounts belong to the logon session, so they '
    "come from the non-elevated endpoint. WebDAV needs the WebClient service enabled."
)


def register(mcp, *, get_desktop, get_analytics):
    @mcp.tool(
        name="Share",
        description=DESCRIPTION,
        annotations=ToolAnnotations(
            title="Share",
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=False,
            openWorldHint=True,
        ),
    )
    @with_analytics(get_analytics(), "Share-Tool")
    def share_tool(
        mode: str = "list",
        name: str = "",
        path: str = "",
        remark: str | None = None,
        max_users: int = 0,
        drive: str = "",
        remote: str = "",
        user: str = "",
        password: str = "",
        persistent: bool | str = False,
        ctx: Context = None,
    ) -> str:
        try:
            return service.run(
                mode=mode,
                name=name,
                path=path,
                remark=remark,
                max_users=max_users,
                drive=drive,
                remote=remote,
                user=user,
                password=password,
                persistent=as_bool(persistent, "persistent"),
            )
        except ShareError as exc:
            raise ToolError(str(exc)) from exc
        except ValueError as exc:
            raise ToolError(str(exc)) from exc
        except OSError as exc:  # pragma: no cover - only when netapi32 is unavailable
            logger.warning("Share support unavailable", exc_info=True)
            raise ToolError(f"Share support is unavailable on this system: {exc}") from exc
