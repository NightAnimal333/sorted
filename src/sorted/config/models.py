from __future__ import annotations

from dataclasses import dataclass

from sorted import constants


@dataclass(frozen=True)
class SortingRule:
    extension: str
    target_folder: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "extension", self.extension.lower().lstrip("."))


@dataclass
class SortingConfig:
    rules: list[SortingRule]
    fallback_folder: str = constants.DEFAULT_FALLBACK_FOLDER
    subdirectory_folder: str = constants.DEFAULT_SUBDIRECTORY_FOLDER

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

    def to_dict(self) -> dict:
        return {
            "fallback_folder": self.fallback_folder,
            "subdirectory_folder": self.subdirectory_folder,
            "rules": [
                {"extension": rule.extension, "target_folder": rule.target_folder}
                for rule in self.rules
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> SortingConfig:
        rules = [
            SortingRule(extension=item["extension"], target_folder=item["target_folder"])
            for item in data.get("rules", [])
        ]
        return cls(
            rules=rules,
            fallback_folder=data.get("fallback_folder", constants.DEFAULT_FALLBACK_FOLDER),
            subdirectory_folder=data.get(
                "subdirectory_folder", constants.DEFAULT_SUBDIRECTORY_FOLDER
            ),
        )

    @classmethod
    def default(cls) -> SortingConfig:
        rules = [
            SortingRule(extension=extension, target_folder=target_folder)
            for extension, target_folder in constants.DEFAULT_RULES
        ]
        return cls(rules=rules)
