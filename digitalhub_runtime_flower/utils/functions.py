# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import subprocess
from pathlib import Path


def run_simulation(root: Path, run_args: list[str]) -> None:
    """
    Run a local simulation; raise if ``flwr`` fails.
    """
    subprocess.run(["flwr", "run", *run_args], cwd=root, check=True)
