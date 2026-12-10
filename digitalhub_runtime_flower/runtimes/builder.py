# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import RuntimeBuilder

from digitalhub_runtime_flower.runtimes.runtime import RuntimeFlowerApp


class RuntimeFlowerAppBuilder(RuntimeBuilder):
    """RuntimeFlowerAppBuilder class."""

    RUNTIME_CLASS = RuntimeFlowerApp
