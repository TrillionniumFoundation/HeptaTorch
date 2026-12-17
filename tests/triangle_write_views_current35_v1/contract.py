"""Check the exact2350 source contract and its full original2019 JSON inverse."""
import copy
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/common2019_original35_v1/source-contract.json"
OLD_SHA = "1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"
NEW_SHA = "9c27409e4a541173732fafb22734f81c87b07c381a170447f64f220ffe1b6fb7"

def verify(source, utility):
    need, sha, read = utility.need, utility.sha, utility.read
    need(sha(source) == "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a", "entire exact2350 HIA source")
    raw = read(OLD, OLD_SHA); original = json.loads(raw)
    new_raw = read(HERE / "source-contract.json", NEW_SHA); new = json.loads(new_raw)
    need(new["source_sha256"] == sha(source) and new["native_sha256"] == "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e" and new["functions"] == 2350 and new["units"] == 42, "exact new source contract metadata")
    restored = copy.deepcopy(new)
    fields = ("schema", "source_sha256", "native_sha256", "functions", "units", "readonly_closures")
    for key in fields: restored[key] = original[key]
    need((json.dumps(restored, indent=2) + "\n").encode() == raw, "entire byte-exact original reviewed contract inverse")
    function = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
    matches = function.findall(source); bodies = {name.decode(): body for body, name in matches}
    need(len(matches) == len(bodies) == 2350, "every unique complete source body")
    closures = {}
    for root, expected in original["readonly_closures"].items():
        todo, seen, records, all_ops = [root], set(), {}, set()
        while todo:
            name = todo.pop()
            if name in seen: continue
            need(name in bodies, "all actual transitive callees present")
            seen.add(name); body = bodies[name]
            calls = sorted({x.decode() for x in re.findall(rb'"function":"([^"]+)"', body)})
            typed = {x.decode() for x in re.findall(rb"^\s+[A-Za-z_0-9]+:[A-Za-z_0-9]+ = ([A-Za-z_.0-9]+)\(", body, re.M)}
            complete = {x.decode() for x in re.findall(rb"^\s+[A-Za-z_0-9]+(?::[A-Za-z_0-9]+)? = ([A-Za-z_.0-9]+)\(", body, re.M)}
            need(complete == typed and complete <= set(expected["opcodes"]) and
                 not any(word in op for op in complete for word in ("store", "alloc", "fill", "copy")),
                 "complete typed and untyped instruction census obeys the unchanged original read-only operation allowlist")
            records[name] = dict(sha256=sha(body), calls=calls, opcodes=sorted(typed))
            all_ops.update(typed); todo.extend(calls)
        closures[root] = dict(functions=len(seen), opcodes=sorted(all_ops), records=records)
    need(closures == new["readonly_closures"], "every exact actual2350 transitive read-only function equals the frozen new contract")
    need(bodies["graph_reset"] == new["graph_reset_wrapper"].encode(), "entire original reviewed graph reset wrapper is unchanged")
    return dict(status="PASS_COMPLETE_2019_CONTRACT_INVERSE_AND_ACTUAL2350_READONLY_CLOSURES",
        original=utility.identity(raw), derived=utility.identity(new_raw), changed_fields=list(fields),
        whole_original_byte_inverse=True, original_opcode_allowlists_unchanged=True,
        complete_typed_and_untyped_instruction_census=True,
        complete_closure_function_counts={k: v["functions"] for k, v in closures.items()},
        numerical_owner_or_transition_predicates_changed=False, native_executed=False, Torch_executed=False)
