from digitalhub.factory.registry import registry
from digitalhub.utils.generic_utils import encode_string

from digitalhub_runtime_flower.entities._commons.enums import EntityKinds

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


def test_flower_app_takes_the_code_before_the_source_file(tmp_path):
    client_src = tmp_path / "client.py"
    client_src.write_text("from file")

    function = _build(
        client_app="client:app",
        server_app="server:app",
        client_code="from code",
        client_src=str(client_src),
        server_code="server",
    )

    assert function.spec.fab_source.clientbase64 == encode_string("from code")
