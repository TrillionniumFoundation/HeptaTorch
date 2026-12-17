"""Complete59-function observer lifecycle bridge to the exact current3125 source.

This module proves only source and routing compatibility for the existing full48
observer. All numeric, Owner, Saved, reference, and resource predicates remain
in the original v2 model/engine. An actual candidate gate must still execute.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"(\w+)"\}')
CHANGED = {"backward_execute", "dtype_original_graph_node_release"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete bridge input")
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, name) == getattr(after, name) for name in
        ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))
        and len(raw) == before.st_size, "entire bridge input unchanged")
    need(expected is None or pin(raw) == expected, "complete fixed bridge input: " + str(path))
    return raw


def profile():
    value = json.loads(read(HERE / "bridge-contract.json"))
    need(value["schema"] == "heptatorch.current3125.complete-ad48-lifecycle-bridge.v1",
         "independent current3125 source bridge")
    return value


def partition(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "every complete runtime function exactly once")
    return result


def body_pin(value):
    return {name: value[name] for name in ("bytes", "sha256")}


def once(raw, before, after):
    need(before != after and raw.count(before) == 1 and after not in raw,
         "unique whole-function inverse change")
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw,
         "whole function reversible")
    return result


def prove(raw, original_contract_raw, owner_raw):
    spec = profile()
    old = json.loads(original_contract_raw)
    need(pin(raw) == spec["aggregate"] and len(partition(raw)) == spec["functions"] == 3125,
         "entire exact current3125 runtime")
    need(pin(original_contract_raw) == body_pin(spec["original_contract"]),
         "complete original59 lifecycle contract")
    need(old["schema"] == "heptatorch.typed2990.ad48.source-bound-observer-lifecycle.v2"
         and len(old["functions"]) == 59, "all original59 fields and predicates retained")
    need(pin(owner_raw) == old["owner_driver"]["identity"], "entire original Owner commit driver")
    bodies = partition(raw)
    unchanged = {}
    for name, expected in old["functions"].items():
        need(name in bodies, "every original lifecycle name remains")
        if name not in CHANGED:
            need(pin(bodies[name]) == expected, "whole original lifecycle body unchanged: " + name)
            unchanged[name] = expected
    need(len(unchanged) == 57, "all57 complete unchanged lifecycle bodies")
    originals = {}
    for name, row in spec["complete_original_changed_functions"].items():
        originals[name] = row["body"].encode()
        need(pin(originals[name]) == body_pin(row) == old["functions"][name],
             "whole original changed body independently locked")
    need(set(originals) == CHANGED, "only two explicit original source bridges")
    for name, row in spec["complete_current_route_functions"].items():
        need(name in bodies and bodies[name] == row["body"].encode()
             and pin(bodies[name]) == body_pin(row), "entire current route body: " + name)

    previous = once(bodies["halfmmad2962_previous_backward_execute"],
                    b"fn halfmmad2962_previous_backward_execute(", b"fn backward_execute(")
    need(previous == originals["backward_execute"], "complete previous backward body preserved")
    recovered_release = once(bodies["dtype_original_graph_node_release"],
        b'{"function":"halfscalar2975_previous_dtype_original_graph_node_release"}',
        b'{"function":"unifiedhalf2876_previous_dtype_original_graph_node_release"}')
    need(recovered_release == originals["dtype_original_graph_node_release"],
         "complete original graph release restored by one exact fallback name")
    need(bodies["unifiedhalf2876_previous_dtype_original_graph_node_release"]
         and pin(bodies["unifiedhalf2876_previous_dtype_original_graph_node_release"])
         == old["functions"]["unifiedhalf2876_previous_dtype_original_graph_node_release"],
         "entire bottom release fallback unchanged")
    # Full bodies above are required, in addition to these bounded dispatch
    # constraints. No input-domain assertion is replaced by an actual result.
    selector = bodies["halfmmad2962_selected"]
    need(set(x[1].decode() for x in CALL.finditer(selector))
         == {"halfclone2806_selected", "dptr", "getw"}
         and b'v8:u64 = const() {"value":25}' in selector,
         "new backward selector only reads the exact matmul25 tag")
    leaf_selector = bodies["halfclone2806_selected"]
    need(set(x[1].decode() for x in CALL.finditer(leaf_selector)) == {"getw", "dptr"}
         and b'v12:u64 = const() {"value":4}' in leaf_selector
         and b'v19:u64 = const() {"value":5}' in leaf_selector
         and b'v21:u64 = const() {"value":6}' in leaf_selector,
         "full bounded Half selection has no write/error/allocator effects")
    need(spec["reviewed_domain"]["AD48_node_operations"] == [0, 3, 6, 17, 51]
         and 25 not in spec["reviewed_domain"]["AD48_node_operations"],
         "original48 graph domain remains separate from added matmul routing")
    return dict(schema=spec["schema"], status="PASS_COMPLETE59_SOURCE_LIFECYCLE_BRIDGE",
        aggregate=pin(raw), original_contract=pin(original_contract_raw),
        unchanged_complete_functions=unchanged,
        complete_current_route_functions={n: pin(bodies[n])
            for n in spec["complete_current_route_functions"]},
        old_backward_whole_declaration_inverse=True,
        old_graph_release_whole_single_callee_inverse=True,
        original_owner_driver=pin(owner_raw),
        all59_original_lifecycle_predicates_accounted_for=True,
        native_executed=False, numerical_qualification_transferred=False)


def verify(aggregate):
    spec = profile()
    original = read(ROOT / spec["original_contract"]["path"], body_pin(spec["original_contract"]))
    old = json.loads(original)
    owner = read(ROOT / old["owner_driver"]["path"], old["owner_driver"]["identity"])
    raw = read(aggregate, spec["aggregate"])
    result = prove(raw, original, owner)
    need(read(aggregate, spec["aggregate"]) == raw, "whole current source stable after bridge")
    return result


def corruption_controls(aggregate):
    spec = profile()
    raw = read(aggregate, spec["aggregate"])
    old = read(ROOT / spec["original_contract"]["path"], body_pin(spec["original_contract"]))
    owner_spec = json.loads(old)["owner_driver"]
    owner = read(ROOT / owner_spec["path"], owner_spec["identity"])
    bodies = partition(raw)
    changed = [
        ("unchanged-visited-workspace", raw.replace(bodies["ensure_backward_work"],
             bodies["ensure_backward_work"] + b"\n", 1), old, owner),
        ("new-matmul-dispatch-tag", raw.replace(bodies["halfmmad2962_selected"],
             bodies["halfmmad2962_selected"].replace(b'{"value":25}', b'{"value":3}', 1), 1), old, owner),
        ("new-release-fallback", raw.replace(bodies["dtype_original_graph_node_release"],
             bodies["dtype_original_graph_node_release"].replace(
                 b'{"function":"halfscalar2975_previous_dtype_original_graph_node_release"}',
                 b'{"function":"unifiedhalf2876_previous_dtype_original_graph_node_release"}', 1), 1), old, owner),
        ("full-original-contract", raw, old + b" ", owner),
        ("full-Owner-driver", raw, old, owner + b"\n"),
    ]
    results = []
    for name, candidate, prior, driver in changed:
        need((candidate, prior, driver) != (raw, old, owner), "actual changed bridge negative control")
        try:
            prove(candidate, prior, driver)
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            results.append(dict(name=name, status="PASS_EXPECTED_REJECTION", error=str(exc)))
        else:
            raise ValueError("corrupted complete source bridge accepted: " + name)
    return results


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--aggregate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.aggregate)
    result["corruption_controls"] = corruption_controls(args.aggregate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "aggregate", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
