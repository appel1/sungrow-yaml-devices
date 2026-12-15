"""Optional device grouping for existing Sungrow YAML registry entries."""

from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.start import async_at_started

from .groups import GROUPS

DOMAIN = "sungrow_yaml_devices"
NAMES = {
    "inverter": "Sungrow Inverter",
    "battery": "Sungrow Battery",
    "meter": "Sungrow Meter",
}


async def async_setup_entry(hass, entry):
    entities = er.async_get(hass)
    devices = dr.async_get(hass)

    @callback
    def attach(entity):
        if entity is None or entity.device_id or entity.config_entry_id:
            return
        group = GROUPS.get((entity.domain, entity.platform, entity.unique_id))
        if group is None:
            return
        device = devices.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, group)},
            name=NAMES[group],
        )
        entities.async_update_entity(entity.entity_id, device_id=device.id)

    @callback
    def registry_changed(event):
        if event.data["action"] == "create":
            attach(entities.async_get(event.data["entity_id"]))

    @callback
    def started(hass):
        for key in GROUPS:
            if entity_id := entities.async_get_entity_id(*key):
                attach(entities.async_get(entity_id))
        entry.async_on_unload(
            hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, registry_changed)
        )

    entry.async_on_unload(async_at_started(hass, started))
    return True


async def async_unload_entry(hass, entry):
    """Detach before HA removes the helper's devices, including disabled entities."""
    entities = er.async_get(hass)
    for device in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id):
        for entity in er.async_entries_for_device(
            entities, device.id, include_disabled_entities=True
        ):
            entities.async_update_entity(entity.entity_id, device_id=None)
    return True
