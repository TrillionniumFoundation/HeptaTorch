"""Preserve the complete inherited dispatch partition and add only logical_not60026."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL_SHA256 = "3f20cad1c9c0f25241ffafeb3920d29443cc2cf13efd9745e9f33be27fcdba12"
ALIAS = "rankn_logical_not_previous_command"


def need(value, message):
    if not value:
        raise ValueError(message)


def original():
    path = HERE / "routes_original.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA256, "whole original u64 partition checker")
    spec = importlib.util.spec_from_file_location("common2671_original_routes", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(path.read_bytes() == raw, "original partition checker unchanged during import")
    return result


def check(before, after):
    checker = original()
    old, new = checker.partition(before), checker.partition(after)
    need(set(old["exact_routes"]) == {str(n) for n in range(60010, 60026)},
         "complete fixed common2662 extension allocation")
    need(set(new["exact_routes"]) == {str(n) for n in range(60010, 60027)},
         "exactly one additional numeric opcode class")
    need(new["all_numeric_branch_census"]["60026"] == ["command"], "one public logical_not60026 router")
    need(new["all_numeric_branch_census"]["60025"] == ["rankn_logical_binary_previous_command"],
         "original retained60025 route remains unique")
    need(len(old["complete_models"]) == 17 and len(new["complete_models"]) == 18,
         "every inherited numeric fallback alias including the duplicate60013 overlay")
    need(set(new["complete_models"]) == set(old["complete_models"]) | {ALIAS},
         "no omitted, hidden, or unrelated numeric dispatcher")
    for name, model in old["complete_models"].items():
        target = ALIAS if name == "command" else name
        expected = before[name].replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1) if name == "command" else before[name]
        need(after[target] == expected, "every complete inherited dispatcher body: " + name)
        current = new["complete_models"][target]
        need(all(current[key] == model[key] for key in ("opcode", "selected", "previous", "all_six_arguments_unchanged")),
             "inherited selector and both ordered argument routes: " + name)
    for opcode, names in old["all_numeric_branch_census"].items():
        need(new["all_numeric_branch_census"][opcode] == sorted(ALIAS if name == "command" else name for name in names),
             "complete inherited numeric branch census: " + opcode)
    for opcode, route in old["exact_routes"].items():
        current = new["exact_routes"][opcode]
        need(current["handler"] == route["handler"] and after[current["handler"]] == before[route["handler"]],
             "whole original semantic handler: " + opcode)
        expected_path = ["command", *[ALIAS if name == "command" else name for name in route["complete_wrapper_path"]]]
        need(current["complete_wrapper_path"] == expected_path, "only one new routing decision precedes original route")
    a, b = old["all_other_u64_opcodes"], new["all_other_u64_opcodes"]
    need(a["handler"] == b["handler"] and before[a["handler"]] == after[b["handler"]],
         "complete identical legacy dispatcher for every remaining u64 opcode")
    need(b["complete_wrapper_path"] == ["command", *[ALIAS if n == "command" else n for n in a["complete_wrapper_path"]]],
         "entire complementary u64 class retains the original path")
    need(new["exact_routes"]["60026"]["handler"] == "rankn_logical_not_command"
         and new["exact_routes"]["60026"]["complete_wrapper_path"] == ["command"],
         "direct isolated unary handler without action-based multiplexing")
    need(new["exact_routes"]["60025"]["handler"] == "stridedretain60025_command",
         "retained-gradient actions1 through9 keep their complete original handler")
    return dict(status="PASS_COMPLETE_U64_PARTITION_AND_ALL_INHERITED_ROUTES", parent=old, candidate=new,
                retained_opcode=60025, retained_actions=list(range(1, 10)), logical_not_opcode=60026,
                parent_numeric_dispatchers=17, candidate_numeric_dispatchers=18,
                all_original_handler_bodies_unchanged=True, every_old_alias_preserved=True,
                all_six_request_arguments_unchanged=True, no_parameter_guessing=True, native_executed=False)
