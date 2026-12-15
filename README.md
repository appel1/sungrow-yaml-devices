# Sungrow YAML Devices

[![Validate](https://github.com/appel1/sungrow-yaml-devices/actions/workflows/validate.yml/badge.svg)](https://github.com/appel1/sungrow-yaml-devices/actions/workflows/validate.yml)

An experimental Home Assistant helper for the single-inverter
[Modbus package by Martin Kaiser](https://github.com/mkaiser/Sungrow-SHx-Inverter-Modbus-Home-Assistant).
The registry mapping is derived from that package under the [MIT license](LICENSE).

## Install with HACS

1. Back up Home Assistant and keep the original YAML package enabled.
2. Open HACS → ⋮ → Custom repositories. Add
   `https://github.com/appel1/sungrow-yaml-devices` as **Integration**.
3. Download **Sungrow YAML Devices**, then restart Home Assistant.
4. Go to Settings → Devices & services → Add integration → **Sungrow YAML Devices**.
5. Check the devices and a few entity IDs and history graphs after another restart.

This helper edits the device association of existing YAML registry entries.
It has been tested with simulated registries only. Test on a backup first.

## Upstream checks

GitHub Actions runs HACS validation and compares the mapping against upstream
main on pushes, pull requests, manual runs and Mondays at 06:23 UTC.
A mismatch fails the check and lists affected keys. Review changes manually.
The check does not verify physical devices, register semantics or Home Assistant runtime behavior.

With Python 3.11+ and PyYAML installed, run
`python scripts/check_upstream.py` or pass a local package path as the first argument.

## Scope


This optional custom component groups existing entities from the single-inverter
`modbus_sungrow.yaml` package under Sungrow Inverter, Sungrow Battery and
Sungrow Meter. Keep the YAML package installed. It still handles all reads and
writes. The component adds no entities and opens no connections.

The [mapping](custom_components/sungrow_yaml_devices/groups.py) matches
domain, platform and unique ID, including renamed entities. Entries already
assigned to a device or config entry are skipped. The groups reflect the YAML
definitions, so a group can appear even when its hardware is absent. Automations,
scenes, additional packages and numbered multi-inverter files are outside this mapping.
Review the mapping when updating the package.

## Removal and migration

Use entity IDs in automations and dashboards. Device IDs and device-level area
assignments belong to this temporary component and will not transfer.

Remove the **Sungrow YAML Devices** entry in Settings → Devices & services
while the component is still installed. Verify that entities remain available
without these devices. Then delete only its custom component directory and
restart. For a future integration, follow its migration guide separately.
Avoid running two Modbus clients against the inverter during the switch.

