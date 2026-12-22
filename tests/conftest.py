import pytest

from ats_scorer.config_loader import load_config
from ats_scorer.extract import extract
from ats_scorer.pipeline import analyze
from tests.fixtures.build import build_all


@pytest.fixture(scope="session")
def config():
    return load_config()


@pytest.fixture(scope="session")
def cv_files(tmp_path_factory):
    return build_all(tmp_path_factory.mktemp("cvs"))


@pytest.fixture(scope="session")
def results(cv_files, config):
    return {name: analyze(extract(path), config) for name, path in cv_files.items()}
