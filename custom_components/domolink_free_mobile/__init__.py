"""The DomoLink Free Mobile integration."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service import async_register_admin_service

from .api import FreeMobileApiClient, FreeMobileApiError, FreeMobileAuthError
from .const import (
    CONF_ACCESS_TOKEN,
    CONF_REFRESH_TOKEN,
    CONF_TRUST_UUID,
    DOMAIN,
    SERVICE_GET_PUK,
    format_line_device_name,
)
from .coordinator import FreeMobileDataUpdateCoordinator

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
]

SCHEMA_GET_PUK = vol.Schema(
    {
        vol.Optional("device_id"): str,
        vol.Optional("login"): str,
    }
)


async def _async_handle_get_puk(call: ServiceCall) -> ServiceResponse:
    """Admin-only action to fetch the SIM PUK code on demand and return it in the response."""
    hass = call.hass
    coordinators: list[FreeMobileDataUpdateCoordinator] = [
        coord
        for coord in hass.data.get(DOMAIN, {}).values()
        if isinstance(coord, FreeMobileDataUpdateCoordinator)
    ]
    if not coordinators:
        raise HomeAssistantError("Aucune intégration DomoLink Free Mobile configurée.")

    target_login: str | None = call.data.get("login")
    device_id: str | None = call.data.get("device_id")

    if not target_login and device_id:
        dev_reg = dr.async_get(hass)
        device = dev_reg.async_get(device_id)
        if device:
            for ident_domain, ident_val in device.identifiers:
                if ident_domain == DOMAIN:
                    target_login = str(ident_val)
                    break

    matched_coord: FreeMobileDataUpdateCoordinator | None = None
    matched_login: str | None = None

    if target_login:
        for coord in coordinators:
            if coord.data and target_login in coord.data:
                matched_coord = coord
                matched_login = target_login
                break
    else:
        available = [
            (coord, login)
            for coord in coordinators
            for login in (coord.data or {})
        ]
        if len(available) == 1:
            matched_coord, matched_login = available[0]
        elif len(available) > 1:
            raise HomeAssistantError(
                "Plusieurs lignes Free Mobile sont configurées. Spécifiez 'device_id' ou 'login'."
            )

    if matched_coord is None or matched_login is None:
        raise HomeAssistantError("Ligne Free Mobile introuvable.")

    line = matched_coord.data[matched_login]
    try:
        puk = await matched_coord.async_request_puk(matched_login)
    except FreeMobileAuthError as err:
        if hasattr(matched_coord.entry, "async_start_reauth"):
            matched_coord.entry.async_start_reauth(hass)
        raise HomeAssistantError(
            "Session Free Mobile expirée : veuillez vous ré-authentifier."
        ) from err
    except FreeMobileApiError as err:
        raise HomeAssistantError(f"Impossible de récupérer le code PUK : {err}") from err

    return {
        "line": format_line_device_name(line.msisdn, matched_login),
        "puk": puk,
    }


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up DomoLink Free Mobile from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    def _persist_tokens(new_access: str, new_refresh: str) -> None:
        updated = dict(entry.data)
        updated[CONF_ACCESS_TOKEN] = new_access
        updated[CONF_REFRESH_TOKEN] = new_refresh
        hass.config_entries.async_update_entry(entry, data=updated)

    client = FreeMobileApiClient(
        session=async_get_clientsession(hass),
        access_token=entry.data.get(CONF_ACCESS_TOKEN),
        refresh_token=entry.data.get(CONF_REFRESH_TOKEN),
        trust_uuid=entry.data.get(CONF_TRUST_UUID),
        on_tokens_refreshed=_persist_tokens,
    )
    coordinator = FreeMobileDataUpdateCoordinator(
        hass=hass,
        client=client,
        main_login=str(entry.data[CONF_USERNAME]),
        entry=entry,
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    if not hass.services.has_service(DOMAIN, SERVICE_GET_PUK):
        async_register_admin_service(
            hass,
            DOMAIN,
            SERVICE_GET_PUK,
            _async_handle_get_puk,
            schema=SCHEMA_GET_PUK,
            supports_response=SupportsResponse.ONLY,
        )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        if not hass.data.get(DOMAIN):
            hass.data.pop(DOMAIN, None)
            if hass.services.has_service(DOMAIN, SERVICE_GET_PUK):
                hass.services.async_remove(DOMAIN, SERVICE_GET_PUK)
    return unload_ok
