"""Renderspace plugin — registration.

Wires the tool schemas in ``schemas.py`` to the handlers in ``tools.py``.
Registers tools only: no hooks, no middleware, no slash or CLI commands.
"""

import logging

from . import schemas, tools

logger = logging.getLogger(__name__)

_TOOLSET = "renderspace"


def register(ctx):
    """Register the four Renderspace API tools."""
    for schema, handler in (
        (schemas.CREATE_RENDER, tools.create_render),
        (schemas.GET_RENDER, tools.get_render),
        (schemas.LIST_RENDERS, tools.list_renders),
        (schemas.GET_CREDITS, tools.get_credits),
    ):
        ctx.register_tool(
            name=schema["name"],
            toolset=_TOOLSET,
            schema=schema,
            handler=handler,
            check_fn=tools.check_requirements,
            requires_env=[tools.API_KEY_ENV],
        )
    logger.debug("renderspace: registered 4 tools")
