from sorted.config.profiles import ProfileHistory


def test_recent_paths_empty_when_no_index_file(tmp_path):
    history = ProfileHistory(index_path=tmp_path / "recent_profiles.json")
    assert history.recent_paths() == []


def test_last_used_is_none_when_empty(tmp_path):
    history = ProfileHistory(index_path=tmp_path / "recent_profiles.json")
    assert history.last_used() is None


def test_add_persists_and_is_visible_to_a_new_instance(tmp_path):
    index_path = tmp_path / "recent_profiles.json"
    profile_path = tmp_path / "profile.json"

    ProfileHistory(index_path=index_path).add(profile_path)

    reloaded = ProfileHistory(index_path=index_path)
    assert reloaded.recent_paths() == [profile_path]
    assert reloaded.last_used() == profile_path


def test_add_moves_existing_entry_to_front_without_duplicating(tmp_path):
    index_path = tmp_path / "recent_profiles.json"
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"

    history = ProfileHistory(index_path=index_path)
    history.add(first)
    history.add(second)
    history.add(first)

    assert history.recent_paths() == [first, second]


def test_prune_missing_removes_and_returns_nonexistent_paths(tmp_path):
    index_path = tmp_path / "recent_profiles.json"
    present = tmp_path / "present.json"
    present.write_text("{}", encoding="utf-8")
    missing = tmp_path / "missing.json"

    history = ProfileHistory(index_path=index_path)
    history.add(missing)
    history.add(present)

    removed = history.prune_missing()

    assert removed == [missing]
    assert history.recent_paths() == [present]


def test_prune_missing_returns_empty_list_when_nothing_missing(tmp_path):
    index_path = tmp_path / "recent_profiles.json"
    present = tmp_path / "present.json"
    present.write_text("{}", encoding="utf-8")

    history = ProfileHistory(index_path=index_path)
    history.add(present)

    assert history.prune_missing() == []
    assert history.recent_paths() == [present]
