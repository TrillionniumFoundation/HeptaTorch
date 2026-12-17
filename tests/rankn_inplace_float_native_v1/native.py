"""All original full physical predicates, with an explicitly appended float population."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("inplace_float_native_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
def derive():
    original = OLD / "native.py"
    raw = original.read_bytes()
    lock = c.read(HERE / "original-inputs.json")
    c.need(c.identity(original) == lock["files"]["tests/rankn_inplace_not_v1/native.py"], "entire original native literal and physical reader")
    baseline = c.load(original, "float_population_complete_original_native")
    binding = c.load(HERE / "binding.py", "float_population_whole_source_inverse")

    def combined(rows):
        c.need(len(rows) == 784, "all578 original records plus every206 noAD float record")
        previous, floating = rows[:578], rows[578:]
        result = baseline.population(previous)
        c.need(len(result) == 630 and len(floating) == 206
               and all(row["original_recipe"]["mode"] == "noad" for row in floating)
               and len({(row["id"], row["operator"]) for row in rows}) == len(rows),
               "complete original630 population executed unchanged, disjoint full floating records")
        result += [(row, "root") for row in floating]
        c.need(len(result) == 836 and sum(kind == "view" for _, kind in result) == 52
               and sum(len(row["events"]) for row, _ in result) == 1672,
               "all836 cases and1672 actual matching calls; no original view or float geometry removed")
        return result

    old_function = raw.decode()[raw.decode().index("def population(rows):"):]
    text, proof = binding.apply(raw, [(old_function,
        "def population(rows):\n    return _COMPLETE_COMBINED_POPULATION(rows)\n", 1)],
        "whole original native predicates with appended complete floating population")
    module = types.ModuleType("float_complete_original_native_predicates")
    module.__file__ = str(original)
    module.__dict__["_COMPLETE_COMBINED_POPULATION"] = combined
    exec(compile(text, str(original) + ":full-float-population", "exec", dont_inherit=True, optimize=0), module.__dict__)
    c.need(raw == original.read_bytes(), "all original literal/84-word/8-table/alias/Version predicates unchanged")
    return module, dict(whole_original_source_inverse=proof,
        original_population_function_executed_for_all578_original_rows=True,
        original630_sessions_preserved=True, added206_noad_root_sessions=True,
        all_original_execute_observe_inspect_mutation_creation_and_alias_bodies_unchanged=True)
