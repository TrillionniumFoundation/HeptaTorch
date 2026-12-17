"""Load the exact complete family population with its original producer-relative paths."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "f5b03c2f53bb6d5dcf8dd1207e07581b0403fcd69e61df38aafaab10418ef88e"
ORIGINAL_LOCATION = ROOT / "tests/legacy_autograd_session_reduction_v1/execute.py"
COMPILE_FILENAME = str(ORIGINAL_LOCATION) + ":complete-selected-family"

path = HERE / "sources.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA
specification = importlib.util.spec_from_file_location("reduction_family_population_source", path)
source = importlib.util.module_from_spec(specification)
specification.loader.exec_module(source)
assert path.read_bytes() == raw
originals, sources, proof = source.derive()
value = types.ModuleType("complete_original_selected_reduction_family")
value.__file__ = str(ORIGINAL_LOCATION)
exec(compile(sources["population"], COMPILE_FILENAME, "exec", dont_inherit=True, optimize=0), value.__dict__)
live_before = source.live_code(value, sources["population"], COMPILE_FILENAME)
REQUIRED = value.REQUIRED
family_required = value.family_required
family_counts = value.family_counts
source_check = value.source_check
execute = value.execute


def census():
    assert source.derive() == (originals, sources, proof)
    assert path.read_bytes() == raw
    actual = source.live_code(value, sources["population"], COMPILE_FILENAME)
    assert actual == live_before
    assert REQUIRED is value.REQUIRED and family_required is value.family_required
    assert family_counts is value.family_counts
    assert source_check is value.source_check and execute is value.execute
    assert value.__file__ == str(ORIGINAL_LOCATION)
    return dict(source_inverse=proof, actual_complete_population_code=actual,
        logical_original_source_location=str(ORIGINAL_LOCATION),
        actual_compiled_source_location=COMPILE_FILENAME,
        all_original_producer_relative_paths_preserved=True,
        every_actual_population_callable_admitted=True, native_executed=False, actual_Torch_executed=False)
