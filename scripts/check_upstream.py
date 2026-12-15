"""Check active registry keys without evaluating !secret or Jinja expressions."""

from collections import Counter
from pathlib import Path
from runpy import run_path
import sys
from urllib.request import urlopen

import yaml

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://raw.githubusercontent.com/mkaiser/Sungrow-SHx-Inverter-Modbus-Home-Assistant/main/modbus_sungrow.yaml"
GROUPS = run_path(ROOT / "custom_components/sungrow_yaml_devices/groups.py")["GROUPS"]


class PackageLoader(yaml.SafeLoader):
    pass


PackageLoader.add_constructor("!secret", PackageLoader.construct_scalar)


def registry_keys(package):
    for hub in package["modbus"]:
        for section, rows in hub.items():
            if isinstance(rows, list):
                for row in rows:
                    if isinstance(row, dict) and "unique_id" in row:
                        domain = "switch" if section == "switches" else section.removesuffix("s")
                        yield domain, "modbus", row["unique_id"]
    for row in package.get("sensor", []):
        yield "sensor", row["platform"], row["unique_id"]
    for block in package["template"]:
        for domain, rows in block.items():
            if isinstance(rows, list):
                for row in rows:
                    if isinstance(row, dict) and "unique_id" in row:
                        yield domain, "template", row["unique_id"]


def main():
    if len(sys.argv) > 1:
        data = Path(sys.argv[1]).read_bytes()
    else:
        with urlopen(UPSTREAM, timeout=30) as response:
            data = response.read()
    actual = Counter(registry_keys(yaml.load(data, Loader=PackageLoader)))
    expected = Counter(GROUPS.keys())
    for key in sorted((actual - expected).elements()):
        print("New or repeated upstream key:", key)
    for key in sorted(expected - actual):
        print("Missing upstream key:", key)
    if actual != expected:
        raise SystemExit("Review groups.py against the upstream package.")
    print(f"Matched {len(actual)} registry keys.")


if __name__ == "__main__":
    main()

