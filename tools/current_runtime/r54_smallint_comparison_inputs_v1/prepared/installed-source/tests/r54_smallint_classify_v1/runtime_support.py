"""Closed original inputs and explicit additive comparison namespaces."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def load(repository=None):
    repository = HERE.parents[1] if repository is None else Path(repository).resolve(strict=True)
    strict = module(HERE / "adapters.py", "smallint_explicit_byte_adapters")
    producers = module(HERE / "fixtures.py", "smallint_complete_fixed_inputs")
    manifest = json.loads(strict.read(HERE / "ORIGINAL_INPUTS.json"))
    cases = producers.prepare(repository)
    scopes = strict.prepare(repository, cases, manifest)
    return repository, strict, cases, scopes, manifest


def final_read(repository, strict, manifest, before):
    strict.need(strict.source_inputs(repository, manifest) == before,
                "complete original helper inputs unchanged after actual execution")
