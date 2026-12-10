import pytest
from digitalhub.factory.registry import registry
from digitalhub.utils.exceptions import EntityError
from digitalhub.utils.generic_utils import encode_string

from digitalhub_runtime_flower.entities._commons.enums import EntityKinds
from digitalhub_runtime_flower.utils.configuration import collect_source, generate_pyproject_toml

GIT_SOURCE = "git+https://example.com/group/repo.git"


def _builder():
    return registry.get_entity_builder(EntityKinds.FUNCTION_FLOWER_APP.value)


def _build(**kwargs):
    builder = _builder()
    return builder.build(kind=builder.ENTITY_KIND, project="project", name="function", **kwargs)


def test_flower_app_accepts_a_git_source_alone():
    function = _build(git_source=GIT_SOURCE)

    assert function.spec.fab_source.source == GIT_SOURCE
    assert function.spec.fab_source.clientbase64 is None
    assert function.spec.fab_source.serverbase64 is None


def test_flower_app_with_a_git_source_alone_is_read_back():
    function = _builder().from_dict(_build(git_source=GIT_SOURCE).to_dict())

    assert function.spec.fab_source.source == GIT_SOURCE


@pytest.mark.parametrize("app", ["client", "server"])
def test_flower_app_takes_the_code_or_the_source_file_not_both(tmp_path, app):
    src = tmp_path / f"{app}.py"
    src.write_text("from file")

    with pytest.raises(EntityError, match=f"Only one of '{app}_code' or '{app}_src' can be provided"):
        _build(
            client_app="client:app",
            server_app="server:app",
            client_code="client",
            server_code="server",
            **{f"{app}_src": str(src)},
        )


def test_collect_source_writes_the_apps_code(tmp_path):
    fab_source = {"clientbase64": encode_string("client"), "serverbase64": encode_string("server")}

    assert collect_source(tmp_path, fab_source) is False
    assert (tmp_path / "client.py").read_text() == "client"
    assert (tmp_path / "server.py").read_text() == "server"


def test_collect_source_needs_the_code_of_both_apps(tmp_path):
    with pytest.raises(RuntimeError, match="no clientbase64 or serverbase64"):
        collect_source(tmp_path, {"clientbase64": encode_string("client")})


def test_pyproject_takes_the_app_names(tmp_path):
    generate_pyproject_toml(tmp_path, {}, {"clientapp": "client:app", "serverapp": "pkg.server:server_app"})

    lines = (tmp_path / "pyproject.toml").read_text().splitlines()
    assert 'clientapp = "client:app"' in lines
    assert 'serverapp = "server:server_app"' in lines


def test_pyproject_needs_both_apps(tmp_path):
    with pytest.raises(RuntimeError, match="no serverapp or clientapp"):
        generate_pyproject_toml(tmp_path, {}, {"clientapp": "client:app"})
