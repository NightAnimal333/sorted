from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from sorted import constants

ExcludeKind = Literal["extension", "filename", "directory"]


@dataclass(frozen=True)
class SortingRule:
    extension: str
    target_folder: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "extension", self.extension.lower().lstrip("."))


@dataclass(frozen=True)
class ExcludeRule:
    kind: ExcludeKind
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if self.kind == "extension":
            normalized = normalized.lstrip(".")
        object.__setattr__(self, "value", normalized)

    def matches(self, path: Path) -> bool:
        if self.kind == "directory":
            return path.is_dir() and path.name.lower() == self.value
        if self.kind == "filename":
            return path.is_file() and path.name.lower() == self.value
        if self.kind == "extension":
            return path.is_file() and path.suffix.lower().lstrip(".") == self.value
        return False


@dataclass
class SortingConfig:
    rules: list[SortingRule]
    fallback_folder: str = constants.DEFAULT_FALLBACK_FOLDER
    subdirectory_folder: str = constants.DEFAULT_SUBDIRECTORY_FOLDER
    exclude_rules: list[ExcludeRule] = field(default_factory=list)

    def folder_for(self, extension: str) -> str:
        normalized = extension.lower().lstrip(".")
        for rule in self.rules:
            if rule.extension == normalized:
                return rule.target_folder
        return self.fallback_folder

    def managed_folder_names(self) -> set[str]:
        names = {rule.target_folder for rule in self.rules}
        names.add(self.fallback_folder)
        names.add(self.subdirectory_folder)
        return names

    def matching_exclude_rule(self, path: Path) -> ExcludeRule | None:
        return next((rule for rule in self.exclude_rules if rule.matches(path)), None)

    def to_dict(self) -> dict:
        return {
            "fallback_folder": self.fallback_folder,
            "subdirectory_folder": self.subdirectory_folder,
            "rules": [
                {"extension": rule.extension, "target_folder": rule.target_folder}
                for rule in self.rules
            ],
            "exclude_rules": [
                {"kind": rule.kind, "value": rule.value} for rule in self.exclude_rules
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> SortingConfig:
        rules = [
            SortingRule(extension=item["extension"], target_folder=item["target_folder"])
            for item in data.get("rules", [])
        ]
        exclude_rules = [
            ExcludeRule(kind=item["kind"], value=item["value"])
            for item in data.get("exclude_rules", [])
        ]
        return cls(
            rules=rules,
            fallback_folder=data.get("fallback_folder", constants.DEFAULT_FALLBACK_FOLDER),
            subdirectory_folder=data.get(
                "subdirectory_folder", constants.DEFAULT_SUBDIRECTORY_FOLDER
            ),
            exclude_rules=exclude_rules,
        )

    @classmethod
    def default(cls) -> SortingConfig:
        rules = [
            SortingRule(extension=extension, target_folder=target_folder)
            for extension, target_folder in constants.DEFAULT_RULES
        ]
        return cls(rules=rules)
