
"""Tuya BLE credentials from the official Tuya integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from .tuya_ble import (
    AbstaractTuyaBLEDeviceManager,
    TuyaBLEDeviceCredentials,
)
from .const import (
    CONF_UUID,
    CONF_LOCAL_KEY,
    CONF_DEVICE_NAME,
    CONF_CATEGORY,
    CONF_PRODUCT_ID,
    CONF_PRODUCT_NAME,
    CONF_PRODUCT_MODEL,
)

_LOGGER = logging.getLogger(__name__)


class HASSTuyaBLEDeviceManager(AbstaractTuyaBLEDeviceManager):
    """Get Tuya BLE credentials from the official Tuya QR session."""

    def __init__(self, hass: HomeAssistant, data: dict[str, Any]) -> None:
        self._hass = hass
        self._data = data

    def _get_official_manager(self):
        """Return the manager belonging to the active Tuya QR session."""
        for entry in self._hass.config_entries.async_entries("tuya"):
            if not entry.data.get("user_code"):
                continue

            runtime_data = entry.runtime_data
            if runtime_data is None:
                continue

            manager = getattr(runtime_data, "manager", None)
            if manager is not None:
                return manager

        return None

    async def build_cache(self) -> None:
        """The official Tuya integration maintains its own device cache."""
        return None

    def get_login_from_cache(self) -> None:
        """No separate login is needed."""
        return None

    async def get_device_credentials(
        self,
        address: str,
        force_update: bool = False,
        save_data: bool = False,
    ) -> TuyaBLEDeviceCredentials | None:
        """Find device credentials by Tuya UUID."""
        manager = self._get_official_manager()

        if manager is None:
            _LOGGER.warning("Official Tuya QR session is not available")
            return None

        if force_update:
            await self._hass.async_add_executor_job(
                manager.update_device_cache
            )

        device = next(
            (
                item
                for item in manager.device_map.values()
                if getattr(item, "uuid", None) == address
            ),
            None,
        )

        if device is None:
            _LOGGER.debug("No Tuya device found for UUID %s", address)
            return None

        credentials = TuyaBLEDeviceCredentials(
            uuid=getattr(device, "uuid", "") or "",
            local_key=getattr(device, "local_key", "") or "",
            device_id=getattr(device, "id", "") or "",
            category=getattr(device, "category", "") or "",
            product_id=getattr(device, "product_id", "") or "",
            device_name=getattr(device, "name", "") or "",
            product_model=getattr(device, "model", None),
            product_name=getattr(device, "product_name", None),
        )

        _LOGGER.debug("Retrieved Tuya BLE credentials: %s", credentials)
        return credentials

    @property
    def data(self) -> dict[str, Any]:
        return self._data
