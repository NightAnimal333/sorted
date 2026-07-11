from sorted.core.sorter import FileSorter
from sorted.core.undo import UndoManager


def test_can_undo_is_false_before_any_run():
    assert UndoManager().can_undo() is False


def test_can_undo_is_true_after_recording_a_successful_run(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    operations = FileSorter(sample_config).sort(tmp_path)

    undo_manager = UndoManager()
    undo_manager.record(operations)

    assert undo_manager.can_undo() is True


def test_undo_restores_original_layout(tmp_path, sample_config):
    report = tmp_path / "report.pdf"
    photo = tmp_path / "photo.jpg"
    report.write_text("pdf")
    photo.write_text("jpg")

    operations = FileSorter(sample_config).sort(tmp_path)
    undo_manager = UndoManager()
    undo_manager.record(operations)

    undo_results = undo_manager.undo()

    assert all(op.success for op in undo_results)
    assert report.exists()
    assert photo.exists()
    assert not (tmp_path / "pdfs").exists() or not any((tmp_path / "pdfs").iterdir())


def test_can_undo_is_false_after_undo_completes(tmp_path, sample_config):
    (tmp_path / "report.pdf").write_text("pdf")
    operations = FileSorter(sample_config).sort(tmp_path)

    undo_manager = UndoManager()
    undo_manager.record(operations)
    undo_manager.undo()

    assert undo_manager.can_undo() is False


def test_undo_reports_conflict_when_original_location_is_occupied(tmp_path, sample_config):
    report = tmp_path / "report.pdf"
    report.write_text("pdf")

    operations = FileSorter(sample_config).sort(tmp_path)
    undo_manager = UndoManager()
    undo_manager.record(operations)

    # Something new now occupies the original path.
    report.write_text("a different file created after sorting")

    undo_results = undo_manager.undo()

    assert len(undo_results) == 1
    assert undo_results[0].success is False
    assert undo_results[0].error is not None
    assert (tmp_path / "pdfs" / "report.pdf").exists()
    assert report.read_text() == "a different file created after sorting"


def test_record_ignores_failed_operations_from_the_run(tmp_path, sample_config):
    from sorted.core.models import MoveOperation

    failed_operation = MoveOperation(
        source=tmp_path / "a.pdf", destination=tmp_path / "pdfs" / "a.pdf", success=False, error="conflict"
    )

    undo_manager = UndoManager()
    undo_manager.record([failed_operation])

    assert undo_manager.can_undo() is False
