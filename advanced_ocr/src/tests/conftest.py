import pytest

from advanced_ocr.src.adaptors.logging_config import configure_logging


@pytest.fixture(scope="session", autouse=True)
def journal_de_test():
    configure_logging("logs/test_ocr.log")