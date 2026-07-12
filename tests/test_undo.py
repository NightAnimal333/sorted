from sorted.config.models import ExcludeRule
from sorted.core.sorter import FileSorter
from sorted.core.undo import UndoManager


def test_can_undo_is_false_before_any_run():
    assert UndoManager().can_undo() is False


def test_can_undo_is_true_after_recording_a_successful_run(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    undo_manager = UndoManager()
    undo_manager.record(operations)

    assert undo_manager.can_undo() is True


def test_undo_restores_original_layout(tmp_path, sample_config):
    report = tmp_path / "report.pdf"
    photo = tmp_path / "photo.jpg"
    report.write_text("pdf")
    photo.write_text("jpg")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]
    undo_manager = UndoManager()
    undo_manager.record(operations)

    undo_results = [op for _, _, op in undo_manager.undo()]

    assert all(op.success for op in undo_results)
    assert report.exists()
    assert photo.exists()
    assert not (tmp_path / "pdfs").exists() or not any((tmp_path / "pdfs").iterdir())


def test_can_undo_is_false_after_undo_completes(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]

    undo_manager = UndoManager()
    undo_manager.record(operations)
    list(undo_manager.undo())  # must be fully consumed to clear the recorded run

    assert undo_manager.can_undo() is False


def test_undo_reports_conflict_when_original_location_is_occupied(tmp_path, sample_config):
    report = tmp_path / "report.pdf"
    report.write_text("pdf")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]
    undo_manager = UndoManager()
    undo_manager.record(operations)

    # Something new now occupies the original path.
    report.write_text("a different file created after sorting")

    undo_results = [op for _, _, op in undo_manager.undo()]

    assert len(undo_results) == 1
    assert undo_results[0].success is False
    assert undo_results[0].error is not None
    assert (tmp_path / "pdfs" / "report.pdf").exists()
    assert report.read_text() == "a different file created after sorting"


def test_undo_reports_progress_for_every_reversed_operation(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")
    (tmp_path / "notes.xyz").write_text("data")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]
    undo_manager = UndoManager()
    undo_manager.record(operations)

    progress = [(completed, total) for completed, total, _ in undo_manager.undo()]

    assert progress == [(1, 3), (2, 3), (3, 3)]


def test_record_ignores_failed_operations_from_the_run(tmp_path, sample_config):
    from sorted.core.models import MoveOperation

    failed_operation = MoveOperation(
        source=tmp_path / "a.pdf", destination=tmp_path / "pdfs" / "a.pdf", success=False, error="conflict"
    )

    undo_manager = UndoManager()
    undo_manager.record([failed_operation])

    assert undo_manager.can_undo() is False


def test_record_ignores_excluded_entries_from_the_run(tmp_path, sample_config):
    from sorted.core.models import ExcludedEntry

    excluded_entry = ExcludedEntry(
        path=tmp_path / "report.pdf", rule=ExcludeRule(kind="extension", value="pdf")
    )

    undo_manager = UndoManager()
    undo_manager.record([excluded_entry])

    assert undo_manager.can_undo() is False


def test_undo_leaves_excluded_entries_untouched(tmp_path, sample_config):
    sample_config.exclude_rules.append(ExcludeRule(kind="extension", value="pdf"))
    excluded_file = tmp_path / "report.pdf"
    excluded_file.write_text("pdf")
    (tmp_path / "photo.jpg").write_text("jpg")

    operations = [op for _, _, op in FileSorter(sample_config).sort(tmp_path)]
    undo_manager = UndoManager()
    undo_manager.record(operations)

    undo_results = [op for _, _, op in undo_manager.undo()]

    assert len(undo_results) == 1
    assert undo_results[0].success is True
    assert excluded_file.exists()
    assert (tmp_path / "photo.jpg").exists()
    assert not (tmp_path / "images").exists() or not any((tmp_path / "images").iterdir())
