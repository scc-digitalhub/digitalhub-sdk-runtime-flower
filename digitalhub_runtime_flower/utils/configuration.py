# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from pathlib import Path
from typing import Any

from digitalhub.utils.generic_utils import decode_base64_string
from digitalhub.utils.git_utils import clone_repository
from digitalhub.utils.io_utils import write_text


def collect_source(root: Path, fab_source: dict) -> bool:
    """
    Write the source of the Flower application in ``root``; return whether it was cloned from git.
    """
    source = fab_source.get("source")
    if source is not None:
        clone_repository(root, source.removeprefix("git+"))
        return True
    client_base64 = fab_source.get("clientbase64")
    server_base64 = fab_source.get("serverbase64")
    if client_base64 is None or server_base64 is None:
        raise RuntimeError("The fab_source has no clientbase64 or serverbase64.")
    write_text(root / "client.py", decode_base64_string(client_base64))
    write_text(root / "server.py", decode_base64_string(server_base64))
    return False


def _value_of(value: Any) -> str:
    """Return the typed value as string."""
    if value is None:
        return ""
    if isinstance(value, str):
        return f'"{value}"'
    return str(value)


def generate_pyproject_toml(root: Path, parameters: dict[str, Any], fab_source: dict[str, str]) -> None:
    """
    Write the pyproject.toml of the Flower simulation, with the apps of ``fab_source`` and the run parameters.
    """
    name = parameters.pop("name", "flower-app")
    version = parameters.pop("version", "0.1.0")
    description = parameters.pop("description", "Flower Application")
    publisher = parameters.pop("publisher", "digitalhub-runtime-flower")
    dependencies = ", ".join([f'"{dep}"' for dep in parameters.pop("dependencies", [])])
    packages = ", ".join([f'"{pkg}"' for pkg in parameters.pop("packages", [])])
    server_app = fab_source.get("serverapp")
    client_app = fab_source.get("clientapp")
    if server_app is None or client_app is None:
        raise RuntimeError("The fab_source has no serverapp or clientapp.")

    config = []
    federation_config = []
    for k, v in parameters.items():
        if k.startswith("options."):
            federation_config.append(f"{k} = {_value_of(v)}")
        else:
            config.append(f"{k} = {_value_of(v)}")
    if "options.num-supernodes" not in parameters:
        federation_config.append("options.num-supernodes = 10")

    pyproject = "\n".join(
        [
            "[build-system]",
            'requires = ["hatchling"]',
            'build-backend = "hatchling.build"',
            "",
            "[project]",
            f'name = "{name}"',
            f'version = "{version}"',
            f'description = "{description}"',
            "dependencies = [",
            dependencies,
            "]",
            "",
            "[tool.hatch.build.targets.wheel]",
            f"packages = [{packages}]",
            "",
            "[tool.flwr.app]",
            f'publisher = "{publisher}"',
            "",
            "[tool.flwr.app.components]",
            f'serverapp = "server:{server_app.split(":")[-1]}"',
            f'clientapp = "client:{client_app.split(":")[-1]}"',
            "",
            "[tool.flwr.app.config]",
            "\n".join(config),
            "",
            "[tool.flwr.federations]",
            'default = "local-simulation"',
            "",
            "[tool.flwr.federations.local-simulation]",
            "\n".join(federation_config),
        ]
    )
    write_text(root / "pyproject.toml", pyproject)


def prepare_run_parameters(parameters: dict[str, Any]) -> list[str]:
    """
    Return the ``flwr run`` arguments that pass the run parameters.
    """
    args = []
    for k, v in parameters.items():
        args.extend(["--federation-config" if k.startswith("options.") else "--run-config", f"{k}={v}"])
    return args
