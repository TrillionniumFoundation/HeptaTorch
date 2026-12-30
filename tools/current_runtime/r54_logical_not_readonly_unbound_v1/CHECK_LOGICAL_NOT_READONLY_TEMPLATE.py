"""Local complete-source and unbound-interface checks, with no H or native job."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parent
T = ROOT / "template"
M = ROOT.parent / "logical-not-machine-next-v2/prepared"


def need(x, message):
    if not x:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def module(raw, name):
    result = types.ModuleType(name)
    result.__file__ = name
    exec(compile(raw, name, "exec"), result.__dict__)
    return result


def bodies(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


F = module((T / "MACHINE_BINDING_FACTORY.py").read_bytes(), "_whole_inverse_helpers")
R = module((T / "CURRENT_READONLY_MACHINE_BINDING.unbound.py").read_bytes(), "_readonly_unbound")
B = module((T / "READONLY_BINDING_FACTORY.unbound.py").read_bytes(), "_factory_unbound")
facts = []
negatives = []


def reject(name, fn, expected=None):
    try:
        fn()
    except AssertionError as error:
        if expected is not None:
            need(expected in str(error), "precise rejection: " + name)
        negatives.append(dict(name=name, type=type(error).__name__, message=str(error)))
    else:
        raise AssertionError("negative unexpectedly accepted: " + name)


for name in ("READONLY_WHOLE_INVERSE.unbound.json", "FACTORY_WHOLE_INVERSE.unbound.json",
             "REPLAY_WRAPPER_WHOLE_INVERSE.json", "WRAPPER_CHECKER_WHOLE_INVERSE.json",
             "REPLAY_REQUEST_WHOLE_INVERSE.unbound.json"):
    raw = (T / name).read_bytes()
    inv = json.loads(raw)
    before, after = inv["before"]["whole_utf8"].encode(), inv["after"]["whole_utf8"].encode()
    actual = F.source_inverse(before, after, inv["edits"], inv["schema"])
    need({key: actual[key] for key in actual} == {key: inv[key] for key in actual},
         "every full inverse byte and step: " + name)
    facts.append(dict(name=name, original=pin(before), current=pin(after), complete_edits=len(inv["edits"])))
    for field in ("offset", "input", "output"):
        damaged = copy.deepcopy(inv)
        if field == "offset":
            damaged["edits"][0][field] += 1
        else:
            damaged["edits"][0][field]["sha256"] = "0" * 64
        reject(name + ":wrong-first-" + field,
               lambda x=damaged: F.source_inverse(before, after, x["edits"], x["schema"]))

original_factory = (ROOT / "original/READONLY_BINDING_FACTORY.py").read_bytes()
current_factory = (T / "READONLY_BINDING_FACTORY.unbound.py").read_bytes()
ob, cb = bodies(original_factory), bodies(current_factory)
need(set(ob) == set(cb), "same complete factory callable population")
unchanged_helpers = sorted(name for name in ob if name != "bind")
need(all(ob[name] == cb[name] for name in unchanged_helpers), "all complete original factory helpers unchanged")

readonly_raw = (T / "CURRENT_READONLY_MACHINE_BINDING.unbound.py").read_bytes()
original_readonly = (ROOT / "original/ORIGINAL_READONLY_MACHINE_BINDING.py").read_bytes()
old_defs, new_defs = bodies(original_readonly), bodies(readonly_raw)
need(set(old_defs) == set(new_defs), "same original readonly callable population")
need(all(old_defs[name] == new_defs[name] for name in old_defs if name != "verify_machine_only"),
     "all original readonly parsing and identity helpers unchanged")

controller = (M / "CURRENT_MACHINE_READBACK.py").read_bytes()
q_raw = (M / "REQUEST.ready.json").read_bytes()
q = json.loads(q_raw)
change = json.loads((M / "MACHINE_ADAPTATION.json").read_bytes())
need(len(change["replacements"]) == 129 and len(change["preserved_blocks"]) == 4,
     "original four machine blocks and all129 current changes")
need(R.FROZEN["source_index"] == q["source_index"] and R.FROZEN["native"] == q["native"]
     and R.FROZEN["controller"] == q["readback_controller"]
     and R.FROZEN["machine_request"] == {"path": B.MCONTROL + "/REQUEST.ready.json", **pin(q_raw)}
     and R.FROZEN["actual_report"] is None and R.FROZEN["actual_proof"] is None,
     "all fresh endpoints and both actual inputs unbound")
need(pin(controller[:R.PREFIX["bytes"]]) == R.PREFIX, "entire current machine definition prefix")
blocks = []
for span in R.SPANS:
    raw = controller[span["start"]:span["end"]]
    need(pin(raw) == {key: span[key] for key in ("bytes", "sha256")}, "entire current readonly span")
    blocks.append(raw)
replay_raw = b"def replay_complete_machine():\n" + b"".join(blocks) + b"    return I, M, groups, proof, actual, source_summary, stack\n"
tree = ast.parse(replay_raw)
need(len(tree.body) == 1 and tree.body[0].name == "replay_complete_machine", "original32 case29 function remains exact")
compile(replay_raw, "#original32-case29-complete-current-spans", "exec")
need(b'proof["logical_not_fresh65_product_relation"] = verify_logical_not_complete_products(' in blocks[-1],
     "current whole64 byte relationship remains inside real readonly computation")
need(b'put(' not in replay_raw and b'subprocess' not in replay_raw, "original reusable spans have no publication or child launch")

read_calls = []


def forbidden_read(row):
    read_calls.append(row)
    raise AssertionError("unexpected read before unbound gate")


reject("readonly-genuine-actual-unbound", lambda: R.verify_machine_only(forbidden_read, copy.deepcopy(R.FROZEN)),
       "genuine current machine execution must first bind this template")
bad_request = copy.deepcopy(R.FROZEN)
bad_request["native"]["sha256"] = "0" * 64
reject("readonly-wrong-current-native", lambda: R.verify_machine_only(forbidden_read, bad_request),
       "entire frozen current machine endpoint")
bad_request = copy.deepcopy(R.FROZEN)
bad_request["source_index"]["path"] = "/wrong/source-index.json"
reject("readonly-wrong-current-source", lambda: R.verify_machine_only(forbidden_read, bad_request),
       "entire frozen current machine endpoint")
fq = json.loads((T / "FACTORY_REQUEST.unbound.json").read_bytes())
reject("factory-genuine-job-unbound", lambda: B.bind(forbidden_read, fq),
       "genuine complete machine records must bind this factory")
need(not read_calls, "all unbound and mismatched endpoint gates precede reads")

bound_globals = dict(B.__dict__)
bound_globals["JOB_ID"] = "local-rejection-fixture-only"
bound_globals["WATCHED_INPUT_COUNT"] = 1
bound_only = types.FunctionType(B.bind.__code__, bound_globals, "bind")
reject("factory-request-ready-false", lambda: bound_only(forbidden_read, fq),
       "genuine complete machine execution must bind the readonly factory")
need(not read_calls, "ready-false rejection precedes reads")

verifier = new_defs["verify_machine_only"]
before_proof_read = verifier[:verifier.index(b'packed=complete(expected["compressed"])')]
need(b'index,builder,groups,proof,authority,summary,stack=namespace["replay_complete_machine"]()' in before_proof_read
     and b'need(namespace["R"]["units_decoded"]==64,' in before_proof_read,
     "original32 case30 sees real proof and namespace R.units_decoded64 before archived proof read")
need(verifier.count(b'namespace["R"]={"units_decoded":0}') == 1,
     "same initialized original32 frame-local namespace")

runner = (T / "RUN_READONLY_MACHINE.py").read_bytes()
runner_inverse = json.loads((T / "REPLAY_WRAPPER_WHOLE_INVERSE.json").read_bytes())
need(runner_inverse["before"]["whole_utf8"].encode() == controller
     and runner_inverse["after"]["whole_utf8"].encode() == runner, "complete current machine wrapper derivation")
prefix_end = R.PREFIX["bytes"]
need(runner[:prefix_end] == controller[:prefix_end], "entire current machine definition prefix retained")
start, end = b"\nneed(sys.flags.isolated and sys.flags.no_site", b'R = {"schema":'
resource_block = controller[controller.index(start):controller.index(end)]
need(resource_block == runner[runner.index(start):runner.index(end)],
     "whole original isolation AS CPU output-creation and audit wrapper unchanged")
need(b'resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))' in resource_block
     and b'resource.setrlimit(resource.RLIMIT_CPU, (600, 600))' in resource_block
     and b'OUT.mkdir(parents=True, exist_ok=False)' in resource_block
     and b'"wall_limit_seconds"] == 600' in resource_block,
     "original600-second4GiB create-only execution envelope")
namespace = {"__name__": "_local_exact_readonly_wrapper_inverse", "__file__": "unified-readonly"}
exec(compile(runner[:runner.index(start)], "#readonly-wrapper-definitions", "exec"), namespace)
rows = dict(original_wrapper={"path": "/fixture/original", **pin(controller)},
            replay_controller={"path": "/fixture/current", **pin(runner)},
            wrapper_inverse={"path": "/fixture/inverse", **pin(enc(runner_inverse))})
lookup = {rows["original_wrapper"]["path"]: controller, rows["replay_controller"]["path"]: runner,
          rows["wrapper_inverse"]["path"]: enc(runner_inverse)}
old_argv = namespace["sys"].orig_argv
try:
    namespace["read"] = lambda row: lookup[row["path"]]
    namespace["sys"].orig_argv = ["local-fixture", runner.decode()]
    wrapper_fact = namespace["verify_readonly_replay_adaptation"](rows)
finally:
    namespace["sys"].orig_argv = old_argv
need(wrapper_fact["inverse_edits"] == 2 and wrapper_fact["original_definition_prefix"] == R.PREFIX,
     "whole production wrapper inverse check actually passed locally")

result = dict(schema="r54.logical-not.readonly-template.local-checks.v1",
    status="PASS_WHOLE_SOURCE_RELATIONS_AND_UNBOUND_GATES_ONLY", complete_inverse_checks=facts,
    complete_factory_helpers_unchanged=unchanged_helpers, exact_computational_spans=R.SPANS,
    original32_case29_name_preserved=True, original32_case30_locals_order_preserved=True,
    original_resource_wrapper=pin(resource_block), production_wrapper_inverse_actual=wrapper_fact,
    local_fixture_sys_orig_argv_restored=True, negatives=negatives, negative_count=len(negatives),
    unbound_gates_read_count=len(read_calls), complete_callable_source=pin(replay_raw),
    actual_machine_binding=None, archived_actual_proof_binding=None, readonly_physical_replay=None,
    H_process_started=False, native_executed=False, full_SOURCE_admission=None,
    original32_qualification=None, full3043_qualification=None)
output = ROOT / "LOCAL_TEMPLATE_CHECKS.json"
output.write_bytes(enc(result))
need(output.read_bytes() == enc(result), "complete local check report readback")
print(json.dumps({"status": result["status"], "complete_inverses": len(facts),
                  "negative_count": len(negatives), "read_count_at_unbound_gates": len(read_calls),
                  "readonly_physical_replay": None, "report": pin(output.read_bytes())}, sort_keys=True))
