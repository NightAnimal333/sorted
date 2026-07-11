import pytest

from sorted.config.models import SortingConfig, SortingRule


@pytest.fixture
def sample_config() -> SortingConfig:
    return SortingConfig(
        rules=[
            SortingRule(extension="pdf", target_folder="pdfs"),
            SortingRule(extension="jpg", target_folder="images"),
        ],
        fallback_folder="other",
        subdirectory_folder="folders",
    )
