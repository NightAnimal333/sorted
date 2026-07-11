from sorted.core.sorter import FileSorter


def test_sort_moves_files_by_extension(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")

    operations = FileSorter(sample_config).sort(tmp_path)

    assert all(op.success for op in operations)
    assert (tmp_path / "pdfs" / "report.pdf").exists()
    assert (tmp_path / "images" / "photo.jpg").exists()
    assert not (tmp_path / "report.pdf").exists()


def test_sort_falls_back_for_unmapped_extension(tmp_path, sample_config):
    (tmp_path / "notes.xyz").write_text("data")

    FileSorter(sample_config).sort(tmp_path)

    assert (tmp_path / "other" / "notes.xyz").exists()


def test_sort_reuses_existing_target_folder(tmp_path, sample_config):
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()
    (pdfs_dir / "old.pdf").write_text("old")
    (tmp_path / "new.pdf").write_text("new")

    operations = FileSorter(sample_config).sort(tmp_path)

    assert all(op.success for op in operations)
    assert (pdfs_dir / "old.pdf").exists()
    assert (pdfs_dir / "new.pdf").exists()


def test_sort_empty_directory_returns_no_operations(tmp_path, sample_config):
    assert FileSorter(sample_config).sort(tmp_path) == []


def test_sort_leaves_subdirectories_untouched_by_default(tmp_path, sample_config):
    subdir = tmp_path / "my_folder"
    subdir.mkdir()

    operations = FileSorter(sample_config).sort(tmp_path, move_subdirectories=False)

    assert operations == []
    assert subdir.exists()


def test_sort_sweeps_subdirectories_when_enabled(tmp_path, sample_config):
    subdir = tmp_path / "my_folder"
    subdir.mkdir()

    operations = FileSorter(sample_config).sort(tmp_path, move_subdirectories=True)

    assert all(op.success for op in operations)
    assert (tmp_path / "folders" / "my_folder").exists()
    assert not subdir.exists()


def test_sort_does_not_resweep_managed_folder_names(tmp_path, sample_config):
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()

    operations = FileSorter(sample_config).sort(tmp_path, move_subdirectories=True)

    assert operations == []
    assert pdfs_dir.exists()
    assert not (tmp_path / "folders" / "pdfs").exists()


def test_sort_reports_conflict_instead_of_overwriting(tmp_path, sample_config):
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()
    (pdfs_dir / "report.pdf").write_text("existing")
    incoming = tmp_path / "report.pdf"
    incoming.write_text("incoming")

    operations = FileSorter(sample_config).sort(tmp_path)

    assert len(operations) == 1
    assert operations[0].success is False
    assert operations[0].error is not None
    assert incoming.exists()
    assert (pdfs_dir / "report.pdf").read_text() == "existing"
