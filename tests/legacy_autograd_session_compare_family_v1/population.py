"""Load the entire original population at its complete current receiving producer path."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "864c862fdb6f9db8bc7f47b43df04f5713a1bc976f75986a75a1a9af39c758ac"
ORIGINAL_LOCATION = ROOT / "tests/legacy_autograd_session_compare_v1/execute.py"
COMPILE_FILENAME = str(ORIGINAL_LOCATION) + ":complete-selected-family"

path = HERE / "sources.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA
specification = importlib.util.spec_from_file_location("comparison_family_population_source", path)
source = importlib.util.module_from_spec(specification)
specification.loader.exec_module(source)
assert path.read_bytes() == raw
originals, sources, proof = source.derive()
value = types.ModuleType("complete_original_selected_comparison_family")
value.__file__ = str(ORIGINAL_LOCATION)
exec(compile(sources["population"], COMPILE_FILENAME, "exec", dont_inherit=True, optimize=0), value.__dict__)
live_before = source.live_code(value, sources["population"], COMPILE_FILENAME)
REQUIRED = value.REQUIRED
family_required = value.family_required
source_check = value.source_check
execute = value.execute


def census():
    assert source.derive() == (originals, sources, proof)
    assert path.read_bytes() == raw
    actual = source.live_code(value, sources["population"], COMPILE_FILENAME)
    assert actual == live_before
    assert REQUIRED is value.REQUIRED and family_required is value.family_required
    assert source_check is value.source_check and execute is value.execute
    assert value.__file__ == str(ORIGINAL_LOCATION)
    return dict(source_inverse=proof, actual_complete_population_code=actual,
        logical_original_source_location=str(ORIGINAL_LOCATION),
        actual_compiled_source_location=COMPILE_FILENAME,
        all_original_producer_relative_paths_preserved=False,
        current_receiving_producer_relative_paths_verified=True,
        original_paths_recovered_by_complete_source_inverse=True,
        every_actual_population_callable_admitted=True, native_executed=False, actual_Torch_executed=False)
