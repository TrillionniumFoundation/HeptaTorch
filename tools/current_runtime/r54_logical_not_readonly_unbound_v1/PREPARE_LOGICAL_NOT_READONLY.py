"""Prepare the complete logical_not readonly machine route; actual rows stay unbound."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import types


ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
MACHINE = BASE / "logical-not-machine-next-v2"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
N = H + "/r54-logical-not-readonly-machine-controls-v1"
A = H + "/r54-logical-not-readonly-machine-actual-v1"
MC = H + "/r54-logical-not-machine-readback-controls-v1"
MA = H + "/r54-logical-not-machine-readback-actual-v1"
OUT = ROOT / "template"


def need(value, text):
    if not value:
        raise AssertionError(text)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def mod(raw, name):
    module = types.ModuleType(name)
    module.__file__ = name
    exec(compile(raw, name, "exec"), module.__dict__)
    return module


helper_path = MACHINE / "original/MACHINE_BINDING_FACTORY.py"
helper_raw = helper_path.read_bytes()
need(pin(helper_raw) == {"bytes": 19499, "sha256": "f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81"},
     "complete published inverse helpers")
F = mod(helper_raw, "_readonly_whole_inverse_helpers")
files = {}


def add(name, raw):
    need(name not in files and type(raw) is bytes, "one complete output")
    if name.endswith(".py"):
        ast.parse(raw)
        compile(raw, name, "exec")
    files[name] = raw
    return {"path": N + "/" + name, **pin(raw)}


def line_replace(raw, prefix, value, label):
    rows = [line for line in raw.splitlines(keepends=True) if line.startswith(prefix)]
    need(len(rows) == 1, "one fixed line: " + label)
    return F.replacement(raw, rows[0], value, label)


controller = (MACHINE / "prepared/CURRENT_MACHINE_READBACK.py").read_bytes()
q_raw = (MACHINE / "prepared/REQUEST.ready.json").read_bytes()
q = json.loads(q_raw)
change_raw = (MACHINE / "prepared/MACHINE_ADAPTATION.json").read_bytes()
change = json.loads(change_raw)
original_machine = (MACHINE / "prepared/ORIGINAL_MACHINE_READBACK.py").read_bytes()
F.replay_adaptation(original_machine, controller, change)
need(len(change["replacements"]) == 129, "complete actual current machine adaptation population")
need(pin(controller) == F.ident(q["readback_controller"]), "exact current controller")
launch_raw = (MACHINE / "prepared/LAUNCH.ready.json").read_bytes()
launch = json.loads(launch_raw)
need(launch["stdin"].encode() == q_raw and launch["args"][-1].encode() == controller,
     "complete frozen original machine invocation")
index_raw = (MACHINE / "original/SOURCE_INDEX.actual.json").read_bytes()
index = json.loads(index_raw)
need(pin(index_raw) == F.ident(q["source_index"]), "actual unified source index")
census_raw = (ROOT / "LOCAL_ALL64_DECLARATION_COUNTS.json").read_bytes()
census = json.loads(census_raw)
need(census["units_count"] == 64 and census["all_declarations"] == 8361
     and census["local_definitions"] == 4498 and census["imports"] == 3863,
     "full current64 declared-function census")

original = (ROOT / "original/ORIGINAL_READONLY_MACHINE_BINDING.py").read_bytes()
need(pin(original) == {"bytes": 9546, "sha256": "45ffaf2d797df9f2423f09b643ddc2225500cec2a4401a7fbaabe7057ff45bd2"},
     "entire original R47 readonly verifier")
readonly = original
steps = []
frozen = dict(schema="r54.logical-not.readonly-original65-machine-binding.v1",
              controller=q["readback_controller"], machine_request={"path": MC + "/REQUEST.ready.json", **pin(q_raw)},
              actual_report=None, actual_proof=None, source_index=q["source_index"],
              native=q["native"], full_SOURCE_admission=None)
prefix_end = controller.index(b"need(sys.flags.isolated and sys.flags.no_site")
prefix = pin(controller[:prefix_end])
ranges = [
    ("whole physical110 and original verification modules", b'    I = parse(read(Q["source_index"]))\n',
     b'    observed = {"address_space_limit_bytes":'),
    ("whole original fresh65 state and actual H authority", b'    CR = parse(read(Q["cold_report"]))\n',
     b'    put("ORIGINAL_COLD_H_RECORD_RECHECK.json", encode(actual))\n'),
    ("whole source ABI, all64 machine and full stack/link/image proof", b'    source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent\n',
     b'    raw = encode(proof)\n')]
spans = []
for name, left, right in ranges:
    need(controller.count(left) == controller.count(right) == 1, "unique complete readonly boundaries")
    start, end = controller.index(left), controller.index(right)
    need(start < end, "ordered complete readonly boundaries")
    spans.append(dict(name=name, start=start, end=end, **pin(controller[start:end])))
for key, value in (("FROZEN", frozen), ("PREFIX", prefix), ("SPANS", spans)):
    readonly, edit = line_replace(readonly, (key + "=parse(").encode(),
        (key + "=parse(" + repr(json.dumps(value, sort_keys=True, separators=(",", ":"))) + ")\n").encode(),
        "exact current " + key)
    steps.append(edit)
for before, after, label in [
    (b' need(request==FROZEN,"entire frozen current machine endpoint")\n',
     b' need(request==FROZEN,"entire frozen current machine endpoint")\n need(all(request[key]is not None for key in("machine_request","actual_report","actual_proof")),"genuine current machine execution must first bind this template")\n',
     "reject unbound actual machine endpoints"),
    (b'len(adaptation["replacements"])==21', b'len(adaptation["replacements"])==102', "entire129 original controller edits"),
    (b'r47.page-cursor.readonly-original65-machine-fact.v1', b'r54.logical-not.readonly-original65-machine-fact.v1',
     "explicit unified readonly fact scope"),
    (b' need(report["complete_machine_proof"]==expected and report["original65"]==q["build"]and report["original_cold_authority"]==authority,"entire proof and original cold authority")\n',
     b' need(report["complete_machine_proof"]==expected and report["original65"]==q["build"]and report["original_cold_authority"]==authority,"entire proof and original cold authority")\n need(proof["page_stack_authority"]==authority["page_stack_authority"]and report["logical_not_fresh65_product_relation"]==proof["logical_not_fresh65_product_relation"],"whole freshly recomputed linker authority and unified original65 byte relation")\n',
     "retain the complete new unified and linker proof relationships"),
    (b'  complete_original_cold_authority=authority,source_summary=summary,\n',
     b'  complete_original_cold_authority=authority,source_summary=summary,\n  complete_logical_not_fresh65_product_relation=proof["logical_not_fresh65_product_relation"],\n  complete_page_stack_authority=proof["page_stack_authority"],\n',
     "return complete fresh current relationships")]:
    readonly, edit = F.replacement(readonly, before, after, label)
    steps.append(edit)
need(len(steps) == 8, "complete eight original readonly edits")
readonly_inverse = F.source_inverse(original, readonly, steps,
    "r54.logical-not.readonly-machine.whole-source-adaptation.v1")
readonly_row = add("CURRENT_READONLY_MACHINE_BINDING.unbound.py", readonly)
original_row = add("ORIGINAL_READONLY_MACHINE_BINDING.py", original)
inverse_row = add("READONLY_WHOLE_INVERSE.unbound.json", enc(readonly_inverse))
request_row = add("READONLY_REQUEST.unbound.json", enc(frozen))
helper_row = add("MACHINE_BINDING_FACTORY.py", helper_raw)

old_factory = (ROOT / "original/READONLY_BINDING_FACTORY.py").read_bytes()
factory = old_factory
factory_steps = []
locks = dict(machine_factory=helper_row, readonly_original=original_row, readonly_unbound=readonly_row,
             readonly_inverse=inverse_row, readonly_request=request_row,
             machine_controller=q["readback_controller"], machine_request=frozen["machine_request"],
             machine_adaptation=q["controller_adaptation"], machine_original=q["original_readback_controller"],
             machine_launch={"path": MC + "/LAUNCH.ready.json", **pin(launch_raw)},
             original_build=q["build"], original_inspector=index["source82"]["tools/stack_budget/inspect_stack.py"])
for key, value in (("LOCKS", locks), ("MCONTROL", MC), ("MACTUAL", MA), ("OUTPUT_ROOT", N), ("JOB_ID", None)):
    factory, edit = line_replace(factory, (key + " = ").encode(), (key + " = " + repr(value) + "\n").encode(),
                                 "explicit current factory " + key)
    factory_steps.append(edit)


def factory_edit(before, after, label):
    global factory
    factory, edit = F.replacement(factory, before, after, label)
    factory_steps.append(edit)


factory_edit(b'PASS = "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"\n',
             b'WATCHED_INPUT_COUNT = None\nPASS = "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"\n',
             "actual complete watched population remains unbound")
factory_edit(b'    need(type(request) is dict and request.get("ready") is True,\n',
             b'    need(type(JOB_ID) is str and JOB_ID and type(WATCHED_INPUT_COUNT) is int and WATCHED_INPUT_COUNT > 0,\n         "genuine complete machine records must bind this factory")\n    need(type(request) is dict and request.get("ready") is True,\n',
             "reject unbound machine execution metadata")
factory_edit(b'whole_inverse(original, unbound, old_inverse, 5)', b'whole_inverse(original, unbound, old_inverse, 8)',
             "all eight original readonly source edits")
factory_edit(b'len(change["replacements"]) == 38, "all38 original machine adaptation edits"',
             b'len(change["replacements"]) == 129, "all129 original machine adaptation edits"',
             "all129 original machine adaptations")
factory_edit(b'"r54-smallint-classify-original64-machine-readback-v1"',
             b'"r54-logical-not-original64-machine-readback-v1"', "exact new machine execution key")
factory_edit(b'type(report["watched_inputs"]) is dict and len(report["watched_inputs"]) == 457,\n         "complete actual457 watched inputs"',
             b'type(report["watched_inputs"]) is dict and len(report["watched_inputs"]) == WATCHED_INPUT_COUNT,\n         "complete fixed actual watched inputs"', "bind the entire genuine current watched population")
factory_edit(b'== Q["expected_source_counts"]["external_calls"] == 26480,',
             b'== Q["expected_source_counts"]["external_calls"] == 26479,', "complete current imported-call census")
factory_edit(b'len(stack["per_function_path_bytes"]) == 8360,\n         "all8360 original archived call paths independently recomputed"',
             b'len(stack["per_function_path_bytes"]) == 8361,\n         "all8361 current archived call paths independently recomputed"', "all current declared functions including imports")
factory_edit(b'whole_inverse(original, ready, inverse, 6)', b'whole_inverse(original, ready, inverse, 9)',
             "eight source edits and one genuine endpoint edit")
factory_edit(b'all64_archived_units_checked=True, all8360_archived_stack_paths_recomputed=True,\n                actual457_watched_input_rows_checked=True, archived_original65=Q["build"],',
             b'all64_archived_units_checked=True, all8361_archived_stack_paths_recomputed=True,\n                actual_watched_input_rows_checked=WATCHED_INPUT_COUNT, archived_original65=Q["build"],',
             "explicit current complete proof populations")
factory_edit(b'original14_limits=Q["limits"], original_readonly_five_edits=5, actual_binding_edits=1,\n                complete_readonly_six_edit_inverse=True,',
             b'original14_limits=Q["limits"], original_readonly_eight_edits=8, actual_binding_edits=1,\n                complete_readonly_nine_edit_inverse=True,', "exact current full inverse population")
factory_edit(b'    need(len(proof["units"]) == 64, "all64 complete archived machine units")\n',
             b'    need(proof["page_stack_authority"] == report["original_cold_authority"]["page_stack_authority"]\n         and proof["logical_not_fresh65_product_relation"] == report["logical_not_fresh65_product_relation"],\n         "complete current linker and new product relations retained")\n    relation = proof["logical_not_fresh65_product_relation"]\n    authority = proof["page_stack_authority"]\n    need(relation["schema"] == "r54.logical-not.machine-complete-current-products-and-startup.v1"\n         and relation["current_source_index"] == Q["source_index"] and relation["current_native"] == Q["native"]\n         and relation["whole_current64_decoder_completed"] is True\n         and relation["all64_current_products_checked"] is True and relation["whole_current_link_checked"] is True\n         and relation["old_object_equality_required"] is False and relation["old_native_equality_required"] is False\n         and relation["native_executed"] is False and relation["previous_qualification_inherited"] is False\n         and all(relation[key] is None for key in ("full_SOURCE_admission", "original32_qualification", "full3043_qualification"))\n         and relation["actual_relation"] == authority["whole_image_relation"]\n         and relation["complete_relation"] == authority["whole_image"]\n         and relation["complete_relation"]["current_native"] == ident(Q["native"])\n         and relation["complete_relation"]["whole_actual_HIA_header_executed"] is True\n         and relation["complete_relation"]["complete64_machine_replay_required"] is True\n         and authority["old_object_equality_required"] is False and authority["old_native_equality_required"] is False\n         and authority["all_original_builder_algorithms_unchanged"] is True\n         and authority["original24MiB_resource_test_qualification"] is None,\n         "complete newly compiled current products and exact HIA startup without an old equality assumption")\n    need(len(proof["units"]) == 64, "all64 complete archived machine units")\n',
             "complete current original65 products and whole startup proof, no inherited bytes or qualification")

for line in list(factory.splitlines(keepends=True)):
    if b"r54.smallint-classify." in line:
        factory_edit(line, line.replace(b"r54.smallint-classify.", b"r54.logical-not."),
                     "explicit current schema: " + line.decode().strip().split('"')[1])
factory_inverse = F.source_inverse(old_factory, factory, factory_steps,
    "r54.logical-not.readonly-factory.whole-source-adaptation.v1")
factory_row = add("READONLY_BINDING_FACTORY.unbound.py", factory)
add("FACTORY_WHOLE_INVERSE.unbound.json", enc(factory_inverse))
add("ORIGINAL_READONLY_BINDING_FACTORY.py", old_factory)
unbound_request = dict(schema="r54.logical-not.genuine-readonly-binding-factory-request.v1", ready=False,
    inputs={**locks, **{key: None for key in ("actual_report", "actual_handoff", "actual_start", "actual_status", "actual_streams")}},
    complete_machine_proof=None, job_id=None, output_root=N, full_SOURCE_admission=None, numerical_qualification=None)
add("FACTORY_REQUEST.unbound.json", enc(unbound_request))

old_runner = (ROOT / "original/RUN_READONLY_MACHINE.py").read_bytes()
start = old_runner.index(b"def verify_readonly_replay_adaptation(Q):\n")
stop = old_runner.index(b"\nneed(sys.flags.isolated and sys.flags.no_site", start)
verifier = old_runner[start:stop]
verifier_steps = []
for before, after, label in [
    (b'{"bytes": 44712, "sha256": "05b86f1d455463c15ad74c47750b2f9eaa9de9b099ed3f62566195bc61be75d7"}',
     repr(pin(controller)).encode(), "exact genuine new machine wrapper"),
    (b'original[:28998] == actual[:28998]\n         and pin(actual[:28998]) == {"bytes": 28998, "sha256": "3647c6101ceb39b89dc91a5121125ed94bddb0876e9e5eec83999e63efd7fea7"}',
     ('original[:%d] == actual[:%d]\n         and pin(actual[:%d]) == %r' % (prefix_end, prefix_end, prefix_end, prefix)).encode(),
     "complete original current definition prefix"),
    (b'original_definition_prefix=pin(actual[:28998])',
     ('original_definition_prefix=pin(actual[:%d])' % prefix_end).encode(), "current prefix output identity")]:
    verifier, edit = F.replacement(verifier, before, after, label)
    verifier_steps.append(edit)
verifier_inverse = F.source_inverse(old_runner[start:stop], verifier, verifier_steps,
    "r54.logical-not.readonly-wrapper-checker.whole-adaptation.v1")
old_body = old_runner[old_runner.index(b'R = {"schema":'):]
body = old_body.replace(b"r54.smallint-classify.", b"r54.logical-not.")
need(body.count(b"r54.logical-not.") == old_body.count(b"r54.smallint-classify."), "all exact wrapper schema locators")
runner, edit1 = F.replacement(controller, b"\nneed(sys.flags.isolated and sys.flags.no_site",
    b"\n" + verifier + b"\nneed(sys.flags.isolated and sys.flags.no_site", "append complete readonly wrapper verification")
old_runtime_body = runner[runner.index(b'R = {"schema":'):]
runner, edit2 = F.replacement(runner, old_runtime_body, body, "run the complete original readonly replay with unchanged resource wrapper")
runner_inverse = F.source_inverse(controller, runner, [edit1, edit2],
    "r54.logical-not.complete-readonly-wrapper-derivation.v1")
runner_row = add("RUN_READONLY_MACHINE.py", runner)
wrapper_inverse_row = add("REPLAY_WRAPPER_WHOLE_INVERSE.json", enc(runner_inverse))
add("WRAPPER_CHECKER_WHOLE_INVERSE.json", enc(verifier_inverse))
add("ORIGINAL_RUN_READONLY_MACHINE.py", old_runner)
old_replay = (ROOT / "original/REPLAY_REQUEST.ready.json").read_bytes()
replay = json.loads(old_replay)
replay.update(schema="r54.logical-not.h-original65-readonly-replay-request.v1", ready=False,
    factory=None, factory_request=None, factory_outputs=None, readonly=None, readonly_request=None,
    original_wrapper=q["readback_controller"], output=A, native=q["native"], source_index=q["source_index"],
    replay_controller=runner_row, wrapper_inverse=wrapper_inverse_row)
need(replay["execution"] == q["execution"] and replay["full_SOURCE_admission"] is None
     and replay["numerical_qualification"] is None, "original complete readonly resources and scope")
add("REPLAY_REQUEST.unbound.json", enc(replay))
add("REPLAY_REQUEST_WHOLE_INVERSE.unbound.json", enc(F.metadata_inverse(old_replay, enc(replay),
    "r54.logical-not.readonly-replay-request.whole-inverse.v1")))

for raw, name in ((readonly, "readonly"), (factory, "factory"), (runner, "runner")):
    ast.parse(raw)
    compile(raw, name, "exec")
scope = dict(schema="r54.logical-not.readonly-machine.prepared.v1", status="PREPARED_ACTUAL_MACHINE_ROWS_UNBOUND",
    original_readonly=pin(original), current_readonly=pin(readonly), readonly_edits=len(steps),
    original_factory=pin(old_factory), current_factory=pin(factory), factory_edits=len(factory_steps),
    original_current_machine=pin(controller), readonly_runner=pin(runner), wrapper_edits=2,
    wrapper_checker_edits=3, complete_original_machine_definition_prefix=prefix,
    complete_verbatim_spans=spans, current_declared_function_paths=8361,
    original_limits=q["limits"], original_resource=q["execution"],
    source_index=q["source_index"], native=q["native"], actual_machine_execution=None,
    readonly_execution=None, full_SOURCE_admission=None, original32_qualification=None, full3043_qualification=None,
    numerical_qualification=None, H_process_started=False,
    outputs={name: pin(raw) for name, raw in files.items()})
add("PREPARATION.json", enc(scope))
need(not OUT.exists(), "fresh local template directory")
OUT.mkdir()
for name, raw in files.items():
    (OUT / name).write_bytes(raw)
    need((OUT / name).read_bytes() == raw, "complete local output readback")
print(json.dumps({"status": scope["status"], "file_count": len(files), "readonly_edits": len(steps),
                  "factory_edits": len(factory_steps), "wrapper_edits": 2, "source_index": q["source_index"],
                  "actual_machine_execution": None, "readonly_execution": None}, sort_keys=True))
