# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import os
from types import SimpleNamespace

import pytest
from digitalhub.plugins import Runtime
from digitalhub.utils.generic_utils import encode_string

from digitalhub_runtime_flower.runtimes.runtime import RuntimeFlowerApp
from digitalhub_runtime_flower.utils import configuration

FAB_SOURCE = {
    "clientapp": "client:app",
    "serverapp": "server:app",
    "clientbase64": encode_string("client"),
    "serverbase64": encode_string("server"),
}
GIT_SOURCE = {"source": "git+https://example.com/group/repo.git"}


@pytest.fixture
def runtime(tmp_path, monkeypatch):
    monkeypatch.setattr(Runtime, "_working_dir", lambda self, name: tmp_path)
    monkeypatch.setattr(Runtime, "_validate_task", lambda self, run: "train")
    return RuntimeFlowerApp("project")


@pytest.fixture
def flwr_args(tmp_path, monkeypatch):
    """Put in PATH a fake flwr that writes its arguments, one per line, and exits with FLWR_EXIT."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    flwr = bin_dir / "flwr"
    flwr.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$FLWR_ARGS"\nexit "${FLWR_EXIT:-0}"\n')
    flwr.chmod(0o755)
    args = tmp_path / "args"
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FLWR_ARGS", str(args))
    return args


def _run(fab_source: dict, parameters: dict | None = None) -> SimpleNamespace:
    return SimpleNamespace(id="run-id", spec=SimpleNamespace(fab_source=fab_source, parameters=parameters))


def test_run_fails_when_flwr_fails(runtime, flwr_args, monkeypatch) -> None:
    monkeypatch.setenv("FLWR_EXIT", "1")

    with pytest.raises(RuntimeError, match="exit status 1"):
        runtime.run(_run(FAB_SOURCE))


def test_run_passes_the_parameters_to_flwr_as_they_are(runtime, flwr_args, monkeypatch) -> None:
    monkeypatch.setattr(configuration, "clone_repository", lambda root, url: None)

    runtime.run(_run(GIT_SOURCE, {"model": "it's", "options.num-supernodes": 4}))

    assert flwr_args.read_text().splitlines() == [
        "run",
        "--run-config",
        "model=it's",
        "--federation-config",
        "options.num-supernodes=4",
    ]


def test_run_leaves_the_run_parameters_unchanged(runtime, flwr_args) -> None:
    parameters = {"name": "app", "version": "1.0.0", "dependencies": ["torch"], "lr": 0.1}
    run = _run(FAB_SOURCE, dict(parameters))

    runtime.run(run)

    assert run.spec.parameters == parameters


def test_run_status_has_only_the_state(runtime, flwr_args) -> None:
    assert runtime.run(_run(FAB_SOURCE)) == {"state": "COMPLETED"}
