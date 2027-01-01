# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""BottlePilot: warms the baby bottle to drinking temperature and keeps the feeding log."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import Event, HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    ACTION_LOG,
    ACTION_START,
    ACTION_STOP,
    ATTR_BOTTLE,
    ATTR_BREASTS,
    ATTR_CONFIG_ENTRY_ID,
    ATTR_FRIDGE,
    ATTR_ID,
    ATTR_ML,
    ATTR_MODE,
    ATTR_TIME,
    ATTR_VOLUME,
    BOTTLE_NEW,
    BOTTLE_SAME,
    DOMAIN,
    SERVICE_DELETE_FEEDING,
    SERVICE_LOG_FEEDING,
    SERVICE_DISMISS_SUGGESTION,
    SERVICE_SET_PREFERENCES,
    SERVICE_START,
    SERVICE_STOP,
    SERVICE_UPDATE_FEEDING,
)
from .coordinator import BottlePilotConfigEntry, BottlePilotCoordinator
from .model import Mode

PLATFORMS: list[Platform] = [
    Platform.BUTTON,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_FILE = "bottle-pilot-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"
PANEL_URL_PATH = "bottle-pilot"

_ENTRY = {vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string}
BREASTS = vol.All(cv.string, vol.Match(r"^[LRlr]{0,2}$"))
ML = vol.All(vol.Coerce(int), vol.Range(min=0, max=500))

PREFS_SCHEMA = vol.Schema(
    {
        **_ENTRY,
        vol.Optional(ATTR_VOLUME): vol.All(vol.Coerce(int), vol.Range(min=10, max=300)),
        vol.Optional(ATTR_MODE): vol.In([m.value for m in Mode]),
        vol.Optional(ATTR_FRIDGE): cv.boolean,
    }
)
# bottle: same or new bottle as in the last run (only matters while that one is still warm)
START_SCHEMA = PREFS_SCHEMA.extend({vol.Optional(ATTR_BOTTLE): vol.In([BOTTLE_SAME, BOTTLE_NEW])})
STOP_SCHEMA = vol.Schema(_ENTRY)
LOG_SCHEMA = vol.Schema(
    {
        **_ENTRY,
        vol.Optional(ATTR_TIME): cv.string,
        vol.Optional(ATTR_BREASTS, default=""): vol.Any(BREASTS, ""),
        vol.Optional(ATTR_ML, default=0): ML,
    }
)
UPDATE_SCHEMA = vol.Schema(
    {
        **_ENTRY,
        vol.Required(ATTR_ID): cv.string,
        vol.Optional(ATTR_TIME): cv.string,
        vol.Optional(ATTR_BREASTS): vol.Any(BREASTS, ""),
        vol.Optional(ATTR_ML): ML,
    }
)
DELETE_SCHEMA = vol.Schema({**_ENTRY, vol.Required(ATTR_ID): cv.string})


def _loaded(hass: HomeAssistant) -> list[BottlePilotConfigEntry]:
    return [
        e
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.state is ConfigEntryState.LOADED
    ]


def _coordinator(hass: HomeAssistant, entry_id: str | None) -> BottlePilotCoordinator:
    entries = _loaded(hass)
    if entry_id:
        entries = [e for e in entries if e.entry_id == entry_id]
    if not entries:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="entry_not_found")
    return entries[0].runtime_data


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Serve the card, register it and add the sidebar panel."""
    if getattr(hass, "http", None) is None or "frontend" not in hass.config.components:
        return
    from homeassistant.components import frontend
    from homeassistant.components.http import StaticPathConfig

    path = Path(__file__).parent / "frontend" / CARD_FILE
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(path), False)])
    integration = await async_get_integration(hass, DOMAIN)
    url = f"{CARD_URL}?v={integration.version}"
    frontend.add_extra_js_url(hass, url)
    frontend.async_register_built_in_panel(
        hass,
        component_name="custom",
        sidebar_title="BottlePilot",
        sidebar_icon="mdi:baby-bottle-outline",
        frontend_url_path=PANEL_URL_PATH,
        config={
            "_panel_custom": {
                "name": "bottle-pilot-panel",
                "module_url": url,
                "embed_iframe": False,
                "trust_external": False,
            }
        },
        require_admin=False,
    )


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/subscribe", vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string}
)
@websocket_api.async_response
async def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send the full UI state now and on every change."""
    try:
        coordinator = _coordinator(hass, msg.get(ATTR_CONFIG_ENTRY_ID))
    except ServiceValidationError:
        connection.send_error(msg["id"], "not_found", "BottlePilot is not set up")
        return

    @callback
    def _send() -> None:
        connection.send_message(
            websocket_api.event_message(
                msg["id"],
                {"entry_id": coordinator.config_entry.entry_id, **coordinator.snapshot()},
            )
        )

    connection.subscriptions[msg["id"]] = coordinator.async_add_listener(_send)
    connection.send_result(msg["id"])
    _send()


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/log",
        vol.Required("start"): cv.date,
        vol.Required("end"): cv.date,
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
    }
)
@callback
def ws_log(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send the feedings of some days (a week the user opened in the log)."""
    try:
        coordinator = _coordinator(hass, msg.get(ATTR_CONFIG_ENTRY_ID))
    except ServiceValidationError:
        connection.send_error(msg["id"], "not_found", "BottlePilot is not set up")
        return
    connection.send_result(msg["id"], coordinator.log_between(msg["start"], msg["end"]))


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register actions, websocket command, card and panel."""
    await _async_register_frontend(hass)
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_log)

    async def handle_start(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)).async_start(
            call.data.get(ATTR_VOLUME),
            call.data.get(ATTR_MODE),
            call.data.get(ATTR_FRIDGE),
            call.data.get(ATTR_BOTTLE),
        )

    async def handle_stop(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)).async_stop(by_user=True)

    async def handle_dismiss(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)).async_dismiss_suggestion()

    async def handle_prefs(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)).async_set_preferences(
            call.data.get(ATTR_VOLUME), call.data.get(ATTR_MODE), call.data.get(ATTR_FRIDGE)
        )

    async def handle_log(call: ServiceCall) -> ServiceResponse:
        feeding_id = await _coordinator(
            hass, call.data.get(ATTR_CONFIG_ENTRY_ID)
        ).async_log_feeding(call.data.get(ATTR_TIME), call.data[ATTR_BREASTS], call.data[ATTR_ML])
        return {"id": feeding_id}

    async def handle_update(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)).async_update_feeding(
            call.data[ATTR_ID],
            call.data.get(ATTR_TIME),
            call.data.get(ATTR_BREASTS),
            call.data.get(ATTR_ML),
        )

    async def handle_delete(call: ServiceCall) -> None:
        await _coordinator(hass, call.data.get(ATTR_CONFIG_ENTRY_ID)).async_delete_feeding(
            call.data[ATTR_ID]
        )

    hass.services.async_register(DOMAIN, SERVICE_START, handle_start, START_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_STOP, handle_stop, STOP_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_SET_PREFERENCES, handle_prefs, PREFS_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_DISMISS_SUGGESTION, handle_dismiss, STOP_SCHEMA)
    hass.services.async_register(
        DOMAIN, SERVICE_LOG_FEEDING, handle_log, LOG_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(DOMAIN, SERVICE_UPDATE_FEEDING, handle_update, UPDATE_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_DELETE_FEEDING, handle_delete, DELETE_SCHEMA)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: BottlePilotConfigEntry) -> bool:
    coordinator = BottlePilotCoordinator(hass, entry)
    await coordinator.async_load()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))

    @callback
    def _on_action(event: Event) -> None:
        action = event.data.get("action")
        if action == ACTION_STOP:
            hass.async_create_task(coordinator.async_stop(by_user=True, notify=True))
        elif action == ACTION_LOG:
            hass.async_create_task(coordinator.async_accept_suggestion())
        elif action == ACTION_START:
            hass.async_create_task(coordinator.async_start())

    entry.async_on_unload(hass.bus.async_listen("mobile_app_notification_action", _on_action))
    entry.async_on_unload(coordinator.async_watch_plug())
    entry.async_on_unload(
        async_track_time_interval(hass, coordinator.async_check_prewarm, timedelta(minutes=1))
    )
    return True


async def _async_reload(hass: HomeAssistant, entry: BottlePilotConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: BottlePilotConfigEntry) -> bool:
    coordinator = entry.runtime_data
    if coordinator.run is not None:
        await coordinator.async_stop()
    await coordinator.async_shutdown()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
