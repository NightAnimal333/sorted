from sorted import constants
from sorted.config.models import ExcludeRule, SortingConfig, SortingRule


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
    assert restored.exclude_rules == sample_config.exclude_rules


def test_from_dict_uses_defaults_for_missing_fields():
    config = SortingConfig.from_dict({"rules": []})

    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER
    assert config.subdirectory_folder == constants.DEFAULT_SUBDIRECTORY_FOLDER
    assert config.exclude_rules == []


def test_default_seeds_from_constants():
    config = SortingConfig.default()

    assert len(config.rules) == len(constants.DEFAULT_RULES)
    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER
    assert config.subdirectory_folder == constants.DEFAULT_SUBDIRECTORY_FOLDER
    assert config.folder_for("pdf") == "pdfs"
    assert config.exclude_rules == []


def test_exclude_rule_normalizes_extension_value():
    rule = ExcludeRule(kind="extension", value=" .TMP ")
    assert rule.value == "tmp"


def test_exclude_rule_normalizes_filename_and_directory_value_without_dot_stripping():
    filename_rule = ExcludeRule(kind="filename", value=" Desktop.INI ")
    directory_rule = ExcludeRule(kind="directory", value=" Node_Modules ")

    assert filename_rule.value == "desktop.ini"
    assert directory_rule.value == "node_modules"


def test_exclude_rule_matches_extension_only_for_files(tmp_path):
    rule = ExcludeRule(kind="extension", value="tmp")
    matching_file = tmp_path / "cache.tmp"
    matching_file.write_text("data")
    other_file = tmp_path / "notes.txt"
    other_file.write_text("data")
    same_name_dir = tmp_path / "cache.tmp.d"
    same_name_dir.mkdir()

    assert rule.matches(matching_file) is True
    assert rule.matches(other_file) is False
    assert rule.matches(same_name_dir) is False


def test_exclude_rule_matches_filename_only_for_files(tmp_path):
    rule = ExcludeRule(kind="filename", value="desktop.ini")
    matching_file = tmp_path / "desktop.ini"
    matching_file.write_text("data")
    same_name_dir = tmp_path / "subdir" / "desktop.ini"
    same_name_dir.mkdir(parents=True)

    assert rule.matches(matching_file) is True
    assert rule.matches(same_name_dir) is False


def test_exclude_rule_matches_directory_only_for_directories(tmp_path):
    rule = ExcludeRule(kind="directory", value="node_modules")
    matching_dir = tmp_path / "node_modules"
    matching_dir.mkdir()
    matching_file = tmp_path / "other"
    matching_file.write_text("data")

    assert rule.matches(matching_dir) is True
    assert rule.matches(matching_file) is False


def test_matching_exclude_rule_returns_first_match(tmp_path):
    config = SortingConfig(
        rules=[],
        exclude_rules=[
            ExcludeRule(kind="extension", value="tmp"),
            ExcludeRule(kind="filename", value="desktop.ini"),
        ],
    )
    tmp_file = tmp_path / "cache.tmp"
    tmp_file.write_text("data")
    ini_file = tmp_path / "desktop.ini"
    ini_file.write_text("data")
    plain_file = tmp_path / "notes.txt"
    plain_file.write_text("data")

    assert config.matching_exclude_rule(tmp_file).kind == "extension"
    assert config.matching_exclude_rule(ini_file).kind == "filename"
    assert config.matching_exclude_rule(plain_file) is None
