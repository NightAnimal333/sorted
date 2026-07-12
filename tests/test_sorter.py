from sorted.config.models import ExcludeRule
from sorted.core.models import ExcludedEntry
from sorted.core.sorter import FileSorter


def test_sort_moves_files_by_extension(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    assert all(op.success for op in operations)
    assert (tmp_path / "pdfs" / "report.pdf").exists()
    assert (tmp_path / "images" / "photo.jpg").exists()
    assert not (tmp_path / "report.pdf").exists()


def test_sort_falls_back_for_unmapped_extension(tmp_path, sample_config):
    (tmp_path / "notes.xyz").write_text("data")

    list(FileSorter(sample_config).sort(tmp_path))

    assert (tmp_path / "other" / "notes.xyz").exists()


def test_sort_reuses_existing_target_folder(tmp_path, sample_config):
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()
    (pdfs_dir / "old.pdf").write_text("old")
    (tmp_path / "new.pdf").write_text("new")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    assert all(op.success for op in operations)
    assert (pdfs_dir / "old.pdf").exists()
    assert (pdfs_dir / "new.pdf").exists()


def test_sort_empty_directory_returns_no_operations(tmp_path, sample_config):
    assert list(FileSorter(sample_config).sort(tmp_path)) == []


def test_sort_leaves_subdirectories_untouched_by_default(tmp_path, sample_config):
    subdir = tmp_path / "my_folder"
    subdir.mkdir()

    operations = list(FileSorter(sample_config).sort(tmp_path, move_subdirectories=False))

    assert operations == []
    assert subdir.exists()


def test_sort_sweeps_subdirectories_when_enabled(tmp_path, sample_config):
    subdir = tmp_path / "my_folder"
    subdir.mkdir()

    operations = [
        op for _, _, op in FileSorter(sample_config).sort(tmp_path, move_subdirectories=True)
    ]

    assert all(op.success for op in operations)
    assert (tmp_path / "folders" / "my_folder").exists()
    assert not subdir.exists()


def test_sort_does_not_resweep_managed_folder_names(tmp_path, sample_config):
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()

    operations = list(FileSorter(sample_config).sort(tmp_path, move_subdirectories=True))

    assert operations == []
    assert pdfs_dir.exists()
    assert not (tmp_path / "folders" / "pdfs").exists()


def test_sort_reports_conflict_instead_of_overwriting(tmp_path, sample_config):
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()
    (pdfs_dir / "report.pdf").write_text("existing")
    incoming = tmp_path / "report.pdf"
    incoming.write_text("incoming")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    assert len(operations) == 1
    assert operations[0].success is False
    assert operations[0].error is not None
    assert incoming.exists()
    assert (pdfs_dir / "report.pdf").read_text() == "existing"


def test_sort_reports_progress_for_every_top_level_entry(tmp_path, sample_config):
    # Alphabetical iteration order: my_folder, notes.xyz, photo.jpg, report.pdf.
    # move_subdirectories=True means every one of the 4 entries yields an
    # operation, so completed should count up 1..4 in lockstep with total=4.
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")
    (tmp_path / "notes.xyz").write_text("data")
    (tmp_path / "my_folder").mkdir()

    progress = [
        (completed, total)
        for completed, total, _ in FileSorter(sample_config).sort(tmp_path, move_subdirectories=True)
    ]

    assert progress == [(1, 4), (2, 4), (3, 4), (4, 4)]


def test_sort_progress_advances_even_for_skipped_subdirectory(tmp_path, sample_config):
    # Alphabetical order: my_folder (index 1, skipped — no operation), then
    # report.pdf (index 2, yields an operation). total stays 2 either way.
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "my_folder").mkdir()

    results = list(FileSorter(sample_config).sort(tmp_path, move_subdirectories=False))

    assert len(results) == 1
    completed, total, operation = results[0]
    assert (completed, total) == (2, 2)
    assert operation.source.name == "report.pdf"


def test_sort_leaves_excluded_extension_file_in_place(tmp_path, sample_config):
    sample_config.exclude_rules.append(ExcludeRule(kind="extension", value="pdf"))
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    excluded = [op for op in operations if isinstance(op, ExcludedEntry)]
    assert len(excluded) == 1
    assert excluded[0].path.name == "report.pdf"
    assert excluded[0].rule.kind == "extension"
    assert (tmp_path / "report.pdf").exists()
    assert (tmp_path / "images" / "photo.jpg").exists()


def test_sort_leaves_excluded_filename_file_in_place(tmp_path, sample_config):
    sample_config.exclude_rules.append(ExcludeRule(kind="filename", value="report.pdf"))
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "other.pdf").write_text("pdf")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    excluded = [op for op in operations if isinstance(op, ExcludedEntry)]
    assert len(excluded) == 1
    assert excluded[0].path.name == "report.pdf"
    assert (tmp_path / "report.pdf").exists()
    assert (tmp_path / "pdfs" / "other.pdf").exists()


def test_sort_leaves_excluded_directory_in_place_even_when_sweeping_subdirectories(
    tmp_path, sample_config
):
    sample_config.exclude_rules.append(ExcludeRule(kind="directory", value="node_modules"))
    excluded_dir = tmp_path / "node_modules"
    excluded_dir.mkdir()
    swept_dir = tmp_path / "my_folder"
    swept_dir.mkdir()

    operations = [
        op for _, _, op in FileSorter(sample_config).sort(tmp_path, move_subdirectories=True)
    ]

    excluded = [op for op in operations if isinstance(op, ExcludedEntry)]
    assert len(excluded) == 1
    assert excluded[0].path.name == "node_modules"
    assert excluded_dir.exists()
    assert not swept_dir.exists()
    assert (tmp_path / "folders" / "my_folder").exists()


def test_sort_progress_advances_for_excluded_entries(tmp_path, sample_config):
    # Unlike a skipped managed folder (which yields nothing), an excluded
    # entry does yield — that's what makes it show up in the run summary.
    sample_config.exclude_rules.append(ExcludeRule(kind="extension", value="pdf"))
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")

    progress = [
        (completed, total) for completed, total, _ in FileSorter(sample_config).sort(tmp_path)
    ]

    assert progress == [(1, 2), (2, 2)]
