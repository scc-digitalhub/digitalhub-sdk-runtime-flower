# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import FunctionBuilder

from digitalhub_runtime_flower.entities.function._base.entity import FunctionFlower
from digitalhub_runtime_flower.entities.function.flower_app.utils import source_check


class FunctionFlowerAppBaseBuilder(FunctionBuilder[FunctionFlower]):
    """
    Base of the flower-app function builder: checks the FAB source.
    """

    def build(
        self,
        kind: str,
        project: str,
        name: str,
        uuid: str | None = None,
        version: str | None = None,
        description: str | None = None,
        labels: list[str] | None = None,
        embedded: bool = False,
        **kwargs,
    ) -> FunctionFlower:
        kwargs = source_check(**kwargs)
        return super().build(
            kind=kind,
            project=project,
            name=name,
            uuid=uuid,
            version=version,
            description=description,
            labels=labels,
            embedded=embedded,
            **kwargs,
        )

    def _parse_dict(self, obj: dict) -> dict:
        """
        Get dictionary and parse it to a valid entity dictionary.
        """
        spec_dict = obj.get("spec") or {}
        if fab_source := spec_dict.get("fab_source"):
            spec_dict["fab_source"] = source_check(fab_source=fab_source)["fab_source"]
        return super()._parse_dict(obj)
