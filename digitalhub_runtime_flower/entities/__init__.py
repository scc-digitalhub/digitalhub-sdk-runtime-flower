# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import (
    Action,
    BuildRun,
    ExecFamily,
    ExecutableActions,
    FunctionDef,
    RunDef,
    TaskDef,
)

from digitalhub_runtime_flower.entities._commons.enums import Actions, EntityKinds
from digitalhub_runtime_flower.entities.function._base.entity import FunctionFlower, FunctionFlowerBuild
from digitalhub_runtime_flower.entities.function._base.spec import FunctionSpecFlower
from digitalhub_runtime_flower.entities.function.flower_app.builder import FunctionFlowerAppBaseBuilder
from digitalhub_runtime_flower.entities.function.flower_app.spec import FunctionSpecFlowerApp
from digitalhub_runtime_flower.entities.run._base.status import RunStatusFlowerBuild
from digitalhub_runtime_flower.entities.run.flower_app_train.entity import RunFlowerAppTrain
from digitalhub_runtime_flower.entities.run.flower_app_train.spec import RunSpecFlowerAppTrain
from digitalhub_runtime_flower.entities.run.flower_client_build.spec import RunSpecFlowerClientBuild
from digitalhub_runtime_flower.entities.run.flower_client_deploy.spec import RunSpecFlowerClientDeploy
from digitalhub_runtime_flower.entities.run.flower_server_build.spec import RunSpecFlowerServerBuild
from digitalhub_runtime_flower.entities.run.flower_server_deploy.spec import RunSpecFlowerServerDeploy
from digitalhub_runtime_flower.entities.task.flower_app_train.spec import TaskSpecFlowerAppTrain
from digitalhub_runtime_flower.entities.task.flower_client_build.spec import TaskSpecFlowerClientBuild
from digitalhub_runtime_flower.entities.task.flower_client_deploy.spec import TaskSpecFlowerClientDeploy
from digitalhub_runtime_flower.entities.task.flower_server_build.spec import TaskSpecFlowerServerBuild
from digitalhub_runtime_flower.entities.task.flower_server_deploy.spec import TaskSpecFlowerServerDeploy

# Imported on first use: the entities register even when the runtime cannot be
# imported, and the import error is reported when a run executes locally.
RUNTIME_FLOWER_APP_BUILDER = "digitalhub_runtime_flower.runtimes.builder:RuntimeFlowerAppBuilder"

flower_app = ExecFamily(
    executable=FunctionDef(
        EntityKinds.FUNCTION_FLOWER_APP, FunctionSpecFlowerApp, entity=FunctionFlower, base=FunctionFlowerAppBaseBuilder
    ),
    actions={
        Actions.TRAIN: Action(
            task=TaskDef(EntityKinds.TASK_FLOWER_APP_TRAIN, TaskSpecFlowerAppTrain),
            run=RunDef(EntityKinds.RUN_FLOWER_APP_TRAIN, RunSpecFlowerAppTrain, entity=RunFlowerAppTrain),
        ),
    },
    runtime_builder=RUNTIME_FLOWER_APP_BUILDER,
)

flower_server = ExecFamily(
    executable=FunctionDef(EntityKinds.FUNCTION_FLOWER_SERVER, FunctionSpecFlower, entity=FunctionFlowerBuild),
    actions={
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_FLOWER_SERVER_BUILD, TaskSpecFlowerServerBuild),
            run=RunDef(
                EntityKinds.RUN_FLOWER_SERVER_BUILD,
                RunSpecFlowerServerBuild,
                entity=BuildRun,
                status=RunStatusFlowerBuild,
            ),
        ),
        Actions.DEPLOY: Action(
            task=TaskDef(EntityKinds.TASK_FLOWER_SERVER_DEPLOY, TaskSpecFlowerServerDeploy),
            run=RunDef(EntityKinds.RUN_FLOWER_SERVER_DEPLOY, RunSpecFlowerServerDeploy),
        ),
    },
)

flower_client = ExecFamily(
    executable=FunctionDef(EntityKinds.FUNCTION_FLOWER_CLIENT, FunctionSpecFlower, entity=FunctionFlowerBuild),
    actions={
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_FLOWER_CLIENT_BUILD, TaskSpecFlowerClientBuild),
            run=RunDef(
                EntityKinds.RUN_FLOWER_CLIENT_BUILD,
                RunSpecFlowerClientBuild,
                entity=BuildRun,
                status=RunStatusFlowerBuild,
            ),
        ),
        Actions.DEPLOY: Action(
            task=TaskDef(EntityKinds.TASK_FLOWER_CLIENT_DEPLOY, TaskSpecFlowerClientDeploy),
            run=RunDef(EntityKinds.RUN_FLOWER_CLIENT_DEPLOY, RunSpecFlowerClientDeploy),
        ),
    },
)

entity_plugins = (
    *flower_app.plugins(),
    *flower_server.plugins(),
    *flower_client.plugins(),
)
