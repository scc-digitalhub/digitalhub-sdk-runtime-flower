# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from pathlib import Path

from digitalhub.utils.exceptions import EntityError
from digitalhub.utils.generic_utils import encode_source, encode_string
from digitalhub.utils.uri_utils import has_git_scheme, has_local_scheme


def source_check(**kwargs) -> dict:
    """
    Build the ``fab_source`` of a flower-app function from the source arguments.

    A ``fab_source`` replaces ``git_source``, ``client_app`` and ``server_app``. The code of each
    app is taken from ``*_code`` or ``*_src``, never both, else the base64 of ``fab_source``; a git
    source holds the code, so the apps' code is optional with it.
    """
    fab_source: dict | None = kwargs.pop("fab_source", None)
    git_source: str | None = kwargs.pop("git_source", None)
    client_code: str | None = kwargs.pop("client_code", None)
    server_code: str | None = kwargs.pop("server_code", None)
    client_src: str | None = kwargs.pop("client_src", None)
    server_src: str | None = kwargs.pop("server_src", None)
    client_app: str | None = kwargs.pop("client_app", None)
    server_app: str | None = kwargs.pop("server_app", None)
    if client_code is not None and client_src is not None:
        raise EntityError("Only one of 'client_code' or 'client_src' can be provided.")
    if server_code is not None and server_src is not None:
        raise EntityError("Only one of 'server_code' or 'server_src' can be provided.")
    client_base64 = None
    server_base64 = None
    if fab_source is not None:
        git_source = fab_source.get("source")
        client_app = fab_source.get("clientapp")
        server_app = fab_source.get("serverapp")
        client_base64 = fab_source.get("clientbase64")
        server_base64 = fab_source.get("serverbase64")

    if git_source is not None and not has_git_scheme(git_source):
        raise EntityError("git_source must be a valid git URL.")
    if git_source is None and (client_app is None or server_app is None):
        raise EntityError("Either git_source or both client_app and server_app must be provided.")
    _valid_src(client_src, "client_src")
    _valid_src(server_src, "server_src")
    client_base64 = _encode_source(src=client_src, code=client_code, base64=client_base64)
    if git_source is None and client_base64 is None:
        raise EntityError("Either client_code or client_src must be provided.")
    server_base64 = _encode_source(src=server_src, code=server_code, base64=server_base64)
    if git_source is None and server_base64 is None:
        raise EntityError("Either server_code or server_src must be provided.")

    values = {
        "source": git_source,
        "clientapp": client_app,
        "serverapp": server_app,
        "clientbase64": client_base64,
        "serverbase64": server_base64,
    }
    kwargs["fab_source"] = {key: value for key, value in values.items() if value is not None}
    return kwargs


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
