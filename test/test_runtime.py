# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import digitalhub.stores.session as session_module
import pytest
from digitalhub.plugins import Runtime
from digitalhub.stores.session import Session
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
def project_root(tmp_path, monkeypatch) -> Path:
    """Give the project a local root in ``tmp_path``, without Core."""
    root = tmp_path / "root"
    root.mkdir()
    session = Session(transport=Mock(), identity=Mock())
    session.project("project").remember({}, str(root))
    monkeypatch.setattr(session_module, "_session", session)
    return root


@pytest.fixture
def runtime(project_root, monkeypatch):
    monkeypatch.setattr(Runtime, "_validate_task", lambda self, run: "train")
    return RuntimeFlowerApp("project")


@pytest.fixture
def flwr_args(tmp_path, monkeypatch):
    """Put in PATH a fake flwr that writes its arguments, one per line, then its directory, and exits with FLWR_EXIT."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    flwr = bin_dir / "flwr"
    flwr.write_text('#!/bin/sh\nprintf "%s\\n" "$@" "$PWD" > "$FLWR_ARGS"\nexit "${FLWR_EXIT:-0}"\n')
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

    assert flwr_args.read_text().splitlines()[:-1] == [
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


@pytest.mark.parametrize("exit_code", ["0", "1"])
def test_run_works_outside_the_project_root_and_removes_its_directory(
    runtime, flwr_args, project_root, monkeypatch, exit_code
) -> None:
    monkeypatch.setenv("FLWR_EXIT", exit_code)

    try:
        runtime.run(_run(FAB_SOURCE))
    except RuntimeError:
        pass

    run_dir = Path(flwr_args.read_text().splitlines()[-1])
    assert not run_dir.is_relative_to(project_root)
    assert not run_dir.exists()
