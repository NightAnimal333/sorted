from sorted import constants
from sorted.config.models import SortingConfig, SortingRule
from sorted.config.profiles import ProfileHistory
from sorted.config.repository import ConfigRepository


def test_save_then_load_round_trip(tmp_path, sample_config):
    path = tmp_path / "profile.json"
    repository = ConfigRepository(config_dir=tmp_path)

    repository.save(sample_config, path)
    loaded = repository.load(path)

    assert loaded.rules == sample_config.rules
    assert loaded.fallback_folder == sample_config.fallback_folder
    assert loaded.subdirectory_folder == sample_config.subdirectory_folder


def test_default_config_matches_constants(tmp_path):
    repository = ConfigRepository(config_dir=tmp_path)
    config = repository.default_config()

    assert len(config.rules) == len(constants.DEFAULT_RULES)
    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER


def test_resolve_startup_config_creates_default_profile_on_first_run(tmp_path):
    repository = ConfigRepository(config_dir=tmp_path)
    history = ProfileHistory(index_path=tmp_path / "recent_profiles.json")

    config, path = repository.resolve_startup_config(history)

    assert path == repository.default_profile_path()
    assert path.exists()
    assert history.last_used() == path
    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER


def test_resolve_startup_config_loads_existing_last_used_profile(tmp_path):
    repository = ConfigRepository(config_dir=tmp_path)
    history = ProfileHistory(index_path=tmp_path / "recent_profiles.json")

    custom_path = tmp_path / "custom_profile.json"
    custom_config = SortingConfig(
        rules=[SortingRule(extension="txt", target_folder="documents")],
        fallback_folder="misc",
        subdirectory_folder="dirs",
    )
    repository.save(custom_config, custom_path)
    history.add(custom_path)

    config, path = repository.resolve_startup_config(history)

    assert path == custom_path
    assert config.fallback_folder == "misc"
    assert config.folder_for("txt") == "documents"


def test_resolve_startup_config_recreates_default_if_last_used_was_deleted(tmp_path):
    repository = ConfigRepository(config_dir=tmp_path)
    history = ProfileHistory(index_path=tmp_path / "recent_profiles.json")

    missing_path = tmp_path / "gone_profile.json"
    history.add(missing_path)

    config, path = repository.resolve_startup_config(history)

    assert path == repository.default_profile_path()
    assert path.exists()
    assert config.fallback_folder == constants.DEFAULT_FALLBACK_FOLDER
