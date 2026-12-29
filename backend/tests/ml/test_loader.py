from concurrent.futures import ThreadPoolExecutor

import pytest

from ml import artifacts
from ml.inference import loader


@pytest.fixture
def reads(monkeypatch):
    """Starts with nothing in memory, and records every read from disk."""
    seen = []
    load = artifacts.load

    def counted(name, version):
        seen.append((name, version))
        return load(name, version)

    monkeypatch.setattr(loader, "_loaded", {})
    monkeypatch.setattr(artifacts, "load", counted)
    return seen


def test_a_model_is_read_once_even_with_many_requests_at_once(reads):
    with ThreadPoolExecutor(8) as pool:
        models = list(pool.map(lambda _: loader.live_model("lab")[1], range(40)))
    assert len(reads) == 1
    assert all(model is models[0] for model in models)


def test_switching_versions_loads_the_new_one(reads):
    before, trained = loader.live_model("lab")
    after = artifacts.save("lab", trained, {key: artifacts.list_versions("lab")[0][key] for key in artifacts.DETAILS})
    try:
        artifacts.set_live("lab", after)
        assert loader.live_model("lab")[0] == after
    finally:
        artifacts.set_live("lab", before)
    assert loader.live_model("lab")[0] == before
    assert reads == [("lab", before), ("lab", after), ("lab", before)]
