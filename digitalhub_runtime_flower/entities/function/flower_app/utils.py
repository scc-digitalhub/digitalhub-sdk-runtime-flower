# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import typing
from pathlib import Path

from digitalhub.utils.exceptions import EntityError
from digitalhub.utils.generic_utils import encode_source, encode_string
from digitalhub.utils.uri_utils import has_git_scheme, has_local_scheme

if typing.TYPE_CHECKING:
    from digitalhub_runtime_flower.entities.function._base.entity import FunctionFlower


def source_check(**kwargs) -> dict:
    """
    Build the ``fab_source`` of a flower-app function from the source arguments.
    """
    fab_source: dict | None = kwargs.pop("fab_source", None)
    git_source: str | None = kwargs.pop("git_source", None)
    client_code: str | None = kwargs.pop("client_code", None)
    server_code: str | None = kwargs.pop("server_code", None)
    client_src: str | None = kwargs.pop("client_src", None)
    server_src: str | None = kwargs.pop("server_src", None)
    client_app: str | None = kwargs.pop("client_app", None)
    server_app: str | None = kwargs.pop("server_app", None)

    client_base64 = None
    server_base64 = None
    from_fab_source = False

    if fab_source is not None:
        from_fab_source = True
        git_source = fab_source.get("source")
        client_app = fab_source.get("clientapp")
        server_app = fab_source.get("serverapp")
        client_base64 = fab_source.get("clientbase64")
        server_base64 = fab_source.get("serverbase64")
        # No src in fab_source

    kwargs["fab_source"] = _check_params(
        from_fab_source=from_fab_source,
        git_source=git_source,
        client_src=client_src,
        server_src=server_src,
        client_code=client_code,
        server_code=server_code,
        client_app=client_app,
        server_app=server_app,
        client_base64=client_base64,
        server_base64=server_base64,
    )
    return kwargs


def _check_params(
    from_fab_source: bool = False,
    git_source: str | None = None,
    client_src: str | None = None,
    server_src: str | None = None,
    client_code: str | None = None,
    server_code: str | None = None,
    client_app: str | None = None,
    server_app: str | None = None,
    client_base64: str | None = None,
    server_base64: str | None = None,
) -> dict:
    """
    Check the source arguments and return the FAB source, with the client and server code in base64.
    """

    # Validate inputs
    if git_source is not None:
        if not has_git_scheme(git_source):
            raise EntityError("git_source must be a valid git URL.")
    else:
        if client_app is None or server_app is None:
            raise EntityError("Either git_source or both client_app and server_app must be provided.")

        if client_code is None and client_src is None and client_base64 is None and not from_fab_source:
            raise EntityError("Either client_code or client_src must be provided.")

        if server_code is None and server_src is None and server_base64 is None and not from_fab_source:
            raise EntityError("Either server_code or server_src must be provided.")

    _valid_src(client_src, "client_src")
    _valid_src(server_src, "server_src")

    fab_source = {}

    if git_source is not None:
        fab_source["source"] = git_source

    if client_app is not None:
        fab_source["clientapp"] = client_app

    if server_app is not None:
        fab_source["serverapp"] = server_app

    # A git source holds the code, so the apps' code is optional with it.
    client_base64 = _encode_source(src=client_src, code=client_code, base64=client_base64)
    if client_base64 is not None:
        fab_source["clientbase64"] = client_base64
    elif git_source is None:
        raise EntityError("Either client_src or client_code must be provided.")

    server_base64 = _encode_source(src=server_src, code=server_code, base64=server_base64)
    if server_base64 is not None:
        fab_source["serverbase64"] = server_base64
    elif git_source is None:
        raise EntityError("Either server_src or server_code must be provided.")

    return fab_source


def source_post_check(exec: FunctionFlower) -> FunctionFlower:
    """
    Return the function unchanged: flower-app has no check after creation.
    """
    return exec


def _valid_src(src: str | None, src_type: str) -> None:
    """
    Check that a source path, if given, is an existing local file.
    """
    if src is None:
        return
    if not isinstance(src, str):
        raise EntityError(f"{src_type} must be a string.")
    if not has_local_scheme(src):
        raise EntityError(f"{src_type} must have a valid local path.")
    if not Path(src).is_file():
        raise EntityError(f"{src_type} must point to a valid file.")


def _encode_source(
    src: str | None = None,
    code: str | None = None,
    base64: str | None = None,
) -> str | None:
    """
    Return the code in base64, taken from ``code``, else ``src``, else ``base64``, or None.
    """
    if code is not None:
        return encode_string(code)
    if src is not None:
        return encode_source(src)
    return base64
