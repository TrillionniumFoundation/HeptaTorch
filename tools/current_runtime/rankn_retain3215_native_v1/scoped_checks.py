"""Derive only the fixed3215 partition checker; keep the original55 module untouched."""
import ast
import hashlib
import types

SOURCE = {"bytes": 10471982, "sha256": "71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5"}
ORIGINAL = {"bytes": 47620, "sha256": "17456ce937635a5fe69ab15e16153a3108ba4ed94ee6aea451f0b39e6f609810"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive(original, ledger):
    need(identity(original) == ledger["original"], "entire fixed derivation input")
    current = original
    for row in ledger["edits"]:
        before, after = row["before"].encode("ascii"), row["after"].encode("ascii")
        at = row["at"]
        need(before and after and before != after and current.count(before) == 1
             and current.find(before) == at and identity(current) == row["before_source"],
             "complete unique scoped source edit")
        prior = current
        current = current.replace(before, after, 1)
        need(identity(current) == row["after_source"] and current.count(after) == 1
             and current.replace(after, before, 1) == prior
             and current[:at] + before + current[at + len(after):] == prior,
             "whole intermediate source and both exact inverses")
    need(identity(current) == ledger["current"], "entire derived source")
    global_inverse = coordinate_inverse = current
    for row in reversed(ledger["edits"]):
        before, after, at = row["before"].encode("ascii"), row["after"].encode("ascii"), row["at"]
        need(global_inverse.count(after) == 1
             and coordinate_inverse[at:at + len(after)] == after,
             "whole scoped inverse contexts")
        global_inverse = global_inverse.replace(after, before, 1)
        coordinate_inverse = coordinate_inverse[:at] + before + coordinate_inverse[at + len(after):]
    need(global_inverse == coordinate_inverse == original, "both complete scoped source inverses")
    return current


def definitions(raw):
    text = raw.decode("ascii")
    values = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef):
            need(node.name not in values, "unique complete original Python function")
            values[node.name] = ast.get_source_segment(text, node)
    return values


def bind(original_module, original_raw, contract, record):
    need(identity(original_raw) == ORIGINAL
         and record["schema"] == "heptatorch.rankn-retain3215.scoped-original-partition-derivation.v1"
         and record["original_path"] == "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"
         and record["original_ref"] == "6c31c2b753f923276a2e9138709f6cb3974bcfda"
         and record["function"] == "check_partition"
         and record["original_unit_count"] == 55 and record["current_unit_count"] == 60,
         "exact immutable original55 checker and dedicated3215 derivation")
    need(contract["candidate"] == record["fixed_source"] == SOURCE
         and contract["functions"] == 3215 and contract["units"] == 60,
         "scoped checker is exclusively for the fixed3215 source and60 units")
    original_body = record["complete_original_body"].encode("ascii")
    current_body = record["complete_derived_body"].encode("ascii")
    current_module = derive(original_raw, record["whole_module_ledger"])
    need(derive(original_body, record["whole_function_ledger"]) == current_body
         and original_raw.count(original_body) == 1
         and original_raw.replace(original_body, current_body, 1) == current_module,
         "entire original module changes only the exact complete partition function")
    before, after = definitions(original_raw), definitions(current_module)
    need(list(before) == list(after) and len(before) == 24
         and before["check_partition"] == original_body.decode("ascii").rstrip("\n")
         and after["check_partition"] == current_body.decode("ascii").rstrip("\n"),
         "all24 complete original function boundaries")
    unchanged = [name for name in before if name != "check_partition"]
    need(unchanged == record["unchanged_original_top_level_functions"]
         and all(before[name] == after[name] for name in unchanged),
         "all23 other complete original Python functions unchanged")
    # Copy the namespace rather than replacing any function on the original module.
    snapshot = dict(original_module.__dict__)
    original_function = original_module.check_partition
    scoped = types.ModuleType("retained3215_scoped_original_checks")
    scoped.__dict__.update(snapshot)
    scoped.__name__ = "retained3215_scoped_original_checks"
    exec(compile(current_body, __file__ + ":complete-scoped-check-partition", "exec",
                 dont_inherit=True, optimize=0), scoped.__dict__)
    need(original_module.check_partition is original_function
         and set(original_module.__dict__) == set(snapshot)
         and all(original_module.__dict__[key] is value for key, value in snapshot.items())
         and scoped.check_partition is not original_function
         and all(scoped.__dict__[key] is value for key, value in snapshot.items()
                 if key not in ("check_partition", "__name__")),
         "original55 namespace and every borrowed unchanged helper object preserved")
    scoped.retained3215_partition_check_binding = dict(
        schema="heptatorch.rankn-retain3215.scoped-original-partition-binding.v1",
        fixed_source=SOURCE, functions=3215, original_units=55, current_units=60,
        original_module=identity(original_raw), derived_module=identity(current_module),
        original_function=identity(original_body), derived_function=identity(current_body),
        unchanged_original_functions=unchanged,
        whole_module_global_inverse=True, whole_module_coordinate_inverse=True,
        whole_function_global_inverse=True, whole_function_coordinate_inverse=True,
        original55_module_unchanged=True, original55_namespace_unchanged=True,
        actual_derived_function_compiled=True, checker_executed_by_binding=False,
        all_other_original_partition_predicates_preserved=True)
    return scoped
