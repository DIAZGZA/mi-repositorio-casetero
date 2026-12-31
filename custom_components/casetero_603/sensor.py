"""Plataforma de sensores para el Casetero 603."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging

import aiohttp

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import (
    CONF_STOP_ID,
    DEFAULT_PREFIX,
    DOMAIN,
    LINEAS,
    POSTE_URL,
    SCAN_INTERVAL_SECONDS,
)

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(seconds=SCAN_INTERVAL_SECONDS)


def _to_min(valor) -> int | None:
    """Normaliza un tiempo ('5', '5 min', '5 minutos') a minutos enteros; None si no aplica."""
    if valor is None:
        return None
    texto = str(valor).strip().lower()
    if not texto or any(clave in texto for clave in ("sin", "fin", "no ")):
        return None
    digitos = "".join(ch for ch in texto if ch.isdigit())
    return int(digitos) if digitos else None


class CaseteroCoordinator(DataUpdateCoordinator):
    """Coordina de forma centralizada la descarga de tiempos de un poste."""

    def __init__(self, hass: HomeAssistant, stop_id: str) -> None:
        """Inicializa el coordinador para una parada concreta."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{stop_id}",
            update_interval=SCAN_INTERVAL,
        )
        self._stop_id = stop_id
        # Si el usuario pone solo dígitos, anteponemos el prefijo por defecto
        # (rural- para interurbanos como la 603). Si ya trae prefijo, se respeta.
        self._poste = stop_id if "-" in stop_id else f"{DEFAULT_PREFIX}-{stop_id}"
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict:
        """Descarga y procesa los tiempos del poste (asíncrono, sin bloqueo)."""
        url = POSTE_URL.format(poste=self._poste)
        try:
            async with self._session.get(
                url,
                headers={"Accept": "application/json"},
                timeout=aiohttp.ClientTimeout(total=15),
            ) as resp:
                resp.raise_for_status()
                data = await resp.json(content_type=None)
        except Exception as err:  # noqa: BLE001
            raise UpdateFailed(
                f"Error consultando el poste {self._stop_id}: {err}"
            ) from err

        if isinstance(data, dict) and data.get("error"):
            raise UpdateFailed(f"La API de Zaragoza devolvió: {data['error']}")

        destinos = data.get("destinos", []) if isinstance(data, dict) else []
        buses: list[dict] = []
        for dest in destinos:
            linea = str(dest.get("linea", ""))
            if not any(objetivo in linea for objetivo in LINEAS):
                continue
            texto = dest.get("minutos", dest.get("primero"))
            buses.append(
                {
                    "linea": linea,
                    "destino": dest.get("destino"),
                    "minutos": _to_min(texto),
                    "texto": texto,
                }
            )
        buses.sort(key=lambda b: (b["minutos"] is None, b["minutos"] or 999))
        return {"buses": buses, "actualizado_en": datetime.now().isoformat()}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configura el sensor basándose en la entrada de configuración gráfica."""
    stop_id = config_entry.data[CONF_STOP_ID]
    coordinator = CaseteroCoordinator(hass, stop_id)
    await coordinator.async_config_entry_first_refresh()
    async_add_entities([CaseteroParadaSensor(coordinator, stop_id)])


class CaseteroParadaSensor(CoordinatorEntity, SensorEntity):
    """Representación del tiempo de espera en una parada del Casetero."""

    _attr_icon = "mdi:bus-clock"

    def __init__(self, coordinator: CaseteroCoordinator, stop_id: str) -> None:
        """Inicializa el sensor de la parada."""
        super().__init__(coordinator)
        self._stop_id = stop_id
        self._attr_name = f"Casetero Parada {stop_id}"
        self._attr_unique_id = f"casetero_603_{stop_id}"

    @property
    def native_value(self) -> str:
        """Minutos hasta el próximo autobús de la línea 603/613."""
        buses = (self.coordinator.data or {}).get("buses", [])
        if not buses:
            return "Sin autobuses"
        primero = buses[0]
        if primero["minutos"] is not None:
            return f"{primero['minutos']} min"
        return primero["texto"] or "Desconocido"

    @property
    def extra_state_attributes(self) -> dict:
        """Atributos enriquecidos con el detalle de las próximas llegadas."""
        data = self.coordinator.data or {}
        buses = data.get("buses", [])
        return {
            "parada_solicitada": self._stop_id,
            "destino_inmediato": buses[0]["destino"] if buses else None,
            "proximas_llegadas": [
                f"Línea {b['linea']} dir. {b['destino']}: {b['texto']}" for b in buses
            ],
            "actualizado_en": data.get("actualizado_en"),
        }
