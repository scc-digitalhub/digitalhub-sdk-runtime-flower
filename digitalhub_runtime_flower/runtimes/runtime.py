# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import shutil
import tempfile
import typing
from pathlib import Path

from digitalhub.plugins import Runtime, State, get_logger

from digitalhub_runtime_flower.entities._commons.enums import Actions
from digitalhub_runtime_flower.entities.run.flower_app_train.spec import RunSpecFlowerAppTrain
from digitalhub_runtime_flower.utils.configuration import (
    collect_source,
    generate_pyproject_toml,
    prepare_run_parameters,
)
from digitalhub_runtime_flower.utils.functions import run_simulation

if typing.TYPE_CHECKING:
    from digitalhub.plugins import Run

logger = get_logger(__file__)


class RuntimeFlowerApp(Runtime[RunSpecFlowerAppTrain]):
    """RuntimeFlowerApp class."""

    def run(self, run: Run[RunSpecFlowerAppTrain]) -> dict:
        """
        Run the simulation in a directory of the run, then remove it.
        """
        logger.info("Validating task.")
        action = self._validate_task(run)
        if action != Actions.TRAIN.value:
            raise ValueError(f"Action {action} not supported.")

        logger.info("Starting task.")
        spec = run.spec
        if spec.fab_source is None:
            raise RuntimeError("The run has no fab_source.")

        logger.info("Configure execution.")
        parameters = dict(spec.parameters or {})
        run_dir = Path(tempfile.mkdtemp(prefix="runtime_flower_"))
        try:
            if collect_source(run_dir, spec.fab_source):
                run_args = prepare_run_parameters(parameters)
            else:
                generate_pyproject_toml(run_dir, parameters, spec.fab_source)
                run_args = []

            logger.info("Executing run.")
            self._execute(run_simulation, run_dir, run_args)
        finally:
            shutil.rmtree(run_dir, ignore_errors=True)

        logger.info("Task completed, returning run status.")
        return {"state": State.COMPLETED.value}
