"""Home Assistant custom component entry point for HA Automation Guard."""

from __future__ import annotations

from .linter import lint_ha_yaml

DOMAIN = "ha_automation_guard"


async def async_setup(hass, config):
    """Register the `ha_automation_guard.lint_yaml` service inside Home Assistant."""

    async def handle_lint(call):
        yaml_text = call.data.get("yaml_text", "")
        result = lint_ha_yaml(yaml_text)
        hass.bus.async_fire(f"{DOMAIN}_result", result)

    hass.services.async_register(DOMAIN, "lint_yaml", handle_lint)
    return True
