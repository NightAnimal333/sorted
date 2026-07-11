from sorted import constants
from sorted.config.models import SortingConfig, SortingRule


def test_folder_for_matches_rule(sample_config):
    assert sample_config.folder_for("pdf") == "pdfs"


def test_folder_for_falls_back_when_unmapped(sample_config):
    assert sample_config.folder_for("xyz") == "other"


def test_folder_for_is_case_insensitive_and_ignores_leading_dot(sample_config):
    assert sample_config.folder_for(".PDF") == "pdfs"
    assert sample_config.folder_for("PDF") == "pdfs"


def test_rule_normalizes_extension_on_construction():
    rule = SortingRule(extension=".PDF", target_folder="pdfs")
    assert rule.extension == "pdf"


def test_managed_folder_names_includes_rules_fallback_and_subdirectory(sample_config):
    assert sample_config.managed_folder_names() == {"pdfs", "images", "other", "folders"}


def test_to_dict_from_dict_round_trip(sample_config):
    data = sample_config.to_dict()
    restored = SortingConfig.from_dict(data)

    assert restored.fallback_folder == sample_config.fallback_folder
    assert restored.subdirectory_folder == sample_config.subdirectory_folder
    assert restored.rules == sample_config.rules


def test_from_dict_uses_defaults_for_missing_fields():
    config = SortingConfig.from_dict({"rules": []})

    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER
    assert config.subdirectory_folder == constants.DEFAULT_SUBDIRECTORY_FOLDER


def test_default_seeds_from_constants():
    config = SortingConfig.default()

    assert len(config.rules) == len(constants.DEFAULT_RULES)
    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER
    assert config.subdirectory_folder == constants.DEFAULT_SUBDIRECTORY_FOLDER
    assert config.folder_for("pdf") == "pdfs"
