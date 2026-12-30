"""Preserve the original standalone machine resource/I/O wrapper around readonly replay."""
import ast
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "smallint-machine-v1"
P = HERE / "prepared"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
MC = H + "/r54-smallint-machine-readback-controls-v1"
RC = H + "/r54-smallint-readonly-machine-controls-v1"
RA = H + "/r54-smallint-readonly-machine-actual-v1"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def row(path, raw):
    return dict(path=path, **pin(raw))

def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    assert path.read_bytes() == raw

def prepare():
    original = (BASE / "bound-final/CURRENT_MACHINE_READBACK.py").read_bytes()
    previous = types.ModuleType("_original_machine_factory")
    exec(compile((BASE / "prepared-final/MACHINE_BINDING_FACTORY.py").read_bytes(), "machine_factory", "exec"), previous.__dict__)
    definition = b'''def verify_readonly_replay_adaptation(Q):
    original = read(Q["original_wrapper"])
    need(pin(original) == {"bytes": 44712, "sha256": "05b86f1d455463c15ad74c47750b2f9eaa9de9b099ed3f62566195bc61be75d7"},
         "whole original executed machine wrapper")
    actual = read(Q["replay_controller"])
    need(actual == sys.orig_argv[-1].encode(), "whole executed readonly replay wrapper")
    change = parse(read(Q["wrapper_inverse"]))
    need(change["before"] == dict(**pin(original), whole_utf8=original.decode())
         and change["after"] == dict(**pin(actual), whole_utf8=actual.decode())
         and change["whole_forward_and_reverse"] is True and len(change["edits"]) == 2,
         "complete readonly wrapper inverse endpoints")
    forward = original
    for edit in change["edits"]:
        before, after, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(forward) == edit["input"] and forward[at:at + len(before)] == before,
             "exact readonly wrapper forward input")
        forward = forward[:at] + after + forward[at + len(before):]
        need(pin(forward) == edit["output"], "exact readonly wrapper forward output")
    need(forward == actual, "entire readonly wrapper forward")
    for edit in reversed(change["edits"]):
        before, after, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(forward) == edit["output"] and forward[at:at + len(after)] == after,
             "exact readonly wrapper reverse input")
        forward = forward[:at] + before + forward[at + len(after):]
        need(pin(forward) == edit["input"], "exact readonly wrapper reverse output")
    need(forward == original, "every original standalone wrapper byte recovered")
    need(original[:28998] == actual[:28998]
         and pin(actual[:28998]) == {"bytes": 28998, "sha256": "3647c6101ceb39b89dc91a5121125ed94bddb0876e9e5eec83999e63efd7fea7"},
         "entire original machine definitions retained")
    start, end = b"\\nneed(sys.flags.isolated and sys.flags.no_site", b"R = {"
    a = original[original.index(start):original.index(end, original.index(start))]
    b = actual[actual.index(start):actual.index(end, actual.index(start))]
    need(a == b, "entire original isolation resource create-only no-child wrapper retained")
    return dict(status="PASS_COMPLETE_ORIGINAL_MACHINE_WRAPPER_DERIVATION", before=pin(original),
                after=pin(actual), inverse_edits=2, original_definition_prefix=pin(actual[:28998]),
                complete_resource_and_IO_wrapper=pin(a))


'''
    marker = b'need(sys.flags.isolated and sys.flags.no_site'
    current, e1 = previous.replacement(original, marker, definition + marker, "append exact readonly wrapper inverse verifier")
    start = current.index(b'R = {', current.index(b'\n' + marker) + 1)
    old_tail = current[start:]
    tail = b'''R = {"schema": "r54.smallint-classify.h-original65-readonly-replay.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None,
     "standalone_resource_wrapper_executed": True, "readonly_physical_replay_completed": False}
try:
    need(Q["schema"] == "r54.smallint-classify.h-original65-readonly-replay-request.v1"
         and Q["ready"] is True and Q["full_SOURCE_admission"] is None
         and Q["numerical_qualification"] is None, "explicit complete readonly replay scope")
    R["controller_adaptation"] = verify_readonly_replay_adaptation(Q)
    put("CONTROLLER_ADAPTATION_RECHECK.json", encode(R["controller_adaptation"]))
    observed = {"address_space_limit_bytes": list(resource.getrlimit(resource.RLIMIT_AS)),
                "cpu_limit_seconds": list(resource.getrlimit(resource.RLIMIT_CPU)),
                "cwd": os.getcwd(), "environment": dict(os.environ), "pid": os.getpid(),
                "process_group": os.getpgrp(), "isolated": sys.flags.isolated,
                "no_site": sys.flags.no_site, "dont_write_bytecode": sys.flags.dont_write_bytecode,
                "assertions_enabled": not sys.flags.optimize}
    need(observed["address_space_limit_bytes"] == [4294967296, 4294967296]
         and observed["cpu_limit_seconds"] == [600, 600]
         and observed["cwd"] == Q["execution"]["cwd"]
         and observed["environment"] == Q["execution"]["environment"],
         "readonly process directly observes original POSIX AS CPU cwd environment profile")
    R["observed_execution"] = observed
    factory = module("_smallint_readonly_factory", Q["factory"], ident(Q["factory"]))
    factory_request = parse(read(Q["factory_request"]))
    bound = factory.bind(read, factory_request)
    need(set(bound) == set(Q["factory_outputs"]), "complete actual factory output population")
    for name, raw in bound.items():
        need(read(Q["factory_outputs"][name]) == raw, "entire deterministic actual readonly binding: " + name)
        put("factory-recheck/" + name, raw)
    need(Q["readonly"] == Q["factory_outputs"]["CURRENT_READONLY_MACHINE_BINDING.py"]
         and Q["readonly_request"] == Q["factory_outputs"]["READONLY_REQUEST.ready.json"],
         "same installed factory-produced readonly endpoints")
    readonly = module("_smallint_readonly_machine", Q["readonly"], ident(Q["readonly"]))
    frozen = parse(read(Q["readonly_request"]))
    need(frozen == readonly.FROZEN and frozen["native"] == Q["native"]
         and frozen["source_index"] == Q["source_index"], "same readonly native source and whole request")
    index, fact = readonly.verify_machine_only(read, frozen)
    need(fact["status"] == "PASS_CURRENT_READONLY_ORIGINAL65_MACHINE_REBIND_ONLY"
         and fact["all110_whole_files_checked"] is True and fact["all65_record_bytes_checked"] is True
         and fact["all64_machine_frames_redecoded"] is True and fact["all_stack_paths_recomputed"] is True
         and fact["native"] == Q["native"] and fact["source_index"] == Q["source_index"]
         and fact["original_actual_proof"] == factory_request["complete_machine_proof"]
         and fact["exact_recomputed_proof"] == factory_request["complete_machine_proof"]["decoded"]
         and fact["full_SOURCE_admission"] is None and fact["numerical_qualification"] is None
         and fact["native_executed"] is False and fact["compiler_executed"] is False
         and fact["linker_executed"] is False and fact["resource_wrapper_reexecuted"] is False,
         "entire original readonly computation completed without inherited qualification")
    raw = encode(fact)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete readonly fact compression is lossless")
    result = {"compressed": put("COMPLETE_READONLY_MACHINE_FACT.json.zlib", packed), "decoded": pin(raw)}
    R.update(status="PASS_COMPLETE_ORIGINAL64_READONLY_MACHINE_REPLAY_ONLY", units_decoded=64,
             source_index=Q["source_index"], native=Q["native"], complete_readonly_fact=result,
             complete_machine_proof=fact["original_actual_proof"], exact_recomputed_proof=fact["exact_recomputed_proof"],
             original_machine_job=factory_request["job_id"], stack=fact["stack"], source_summary=fact["source_summary"],
             original_definition_prefix=fact["original_definition_prefix"],
             original_verbatim_spans=fact["verbatim_computational_spans"],
             readonly_physical_replay_completed=True, all110_whole_files_checked=True,
             all65_record_bytes_checked=True, all64_machine_frames_redecoded=True,
             all_stack_paths_recomputed=True, original_resource_profile_record_preserved=True,
             cgroup_qualification=None)
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_READONLY_MACHINE_REPLAY", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc())
try:
    for row in list(WATCH.values()):
        read(row)
    R["all_inputs_unchanged"] = True
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_READONLY_MACHINE_REPLAY", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc(), all_inputs_unchanged=False)
R.update(elapsed_seconds=time.monotonic() - started, cpu_seconds=time.process_time() - cpu, watched_inputs=WATCH)
report = put("REPORT.json", encode(R))
handoff = put("HANDOFF.json", encode({"status": R["status"], "report": report, "native": Q["native"],
              "source_index": Q["source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "complete_readonly_fact": R.get("complete_readonly_fact"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_COMPLETE_ORIGINAL64_READONLY_MACHINE_REPLAY_ONLY" else 1)
'''
    current, e2 = previous.replacement(current, old_tail, tail, "delegate all physical algorithms to unchanged readonly verifier")
    inverse = previous.source_inverse(original, current, [e1, e2],
        "r54.smallint-classify.original-machine-wrapper.readonly-delegation.v1")
    ast.parse(current)
    create(P / "RUN_READONLY_MACHINE.py", current)
    create(P / "REPLAY_WRAPPER_WHOLE_INVERSE.json", enc(inverse))
    factory_raw = (P / "READONLY_BINDING_FACTORY.py").read_bytes()
    factory_request_raw = (P / "FACTORY_REQUEST.ready.json").read_bytes()
    factory_request = json.loads(factory_request_raw)
    frozen = json.loads((P / "READONLY_REQUEST.ready.json").read_bytes())
    output_names = ["CURRENT_READONLY_MACHINE_BINDING.py", "READONLY_REQUEST.ready.json", "READONLY_WHOLE_INVERSE.json",
                    "READONLY_ACTUAL_ENDPOINT_INVERSE.json", "READONLY_REQUEST_WHOLE_INVERSE.json", "BINDING_FACT.json"]
    outputs = {name: row(RC + "/" + name, (P / name).read_bytes()) for name in output_names}
    request = dict(schema="r54.smallint-classify.h-original65-readonly-replay-request.v1", ready=True,
                   execution=dict(cwd=H, environment={"LC_ALL": "C", "PATH": ""}, wall_limit_seconds=600),
                   output=RA, source_index=frozen["source_index"], native=frozen["native"],
                   original_wrapper=row(MC + "/CURRENT_MACHINE_READBACK.py", original),
                   replay_controller=row(RC + "/RUN_READONLY_MACHINE.py", current),
                   wrapper_inverse=row(RC + "/REPLAY_WRAPPER_WHOLE_INVERSE.json", enc(inverse)),
                   factory=row(RC + "/READONLY_BINDING_FACTORY.py", factory_raw),
                   factory_request=row(RC + "/FACTORY_REQUEST.ready.json", factory_request_raw),
                   factory_outputs=outputs, readonly=outputs["CURRENT_READONLY_MACHINE_BINDING.py"],
                   readonly_request=outputs["READONLY_REQUEST.ready.json"],
                   full_SOURCE_admission=None, numerical_qualification=None)
    create(P / "REPLAY_REQUEST.ready.json", enc(request))
    launch_raw = (BASE / "bound-final/LAUNCH.ready.json").read_bytes()
    old_launch = json.loads(launch_raw)
    launch = dict(old_launch)
    launch["args"] = ["-I", "-S", "-B", "-c", current.decode()]
    launch["stdin"] = enc(request).decode()
    launch["idempotency_key"] = "r54-smallint-classify-original64-readonly-replay-v1"
    launch_inverse = previous.metadata_inverse(launch_raw, enc(launch),
        "r54.smallint-classify.original-machine-launch.readonly-delegation.v1")
    assert {tuple(e["path"]) for e in launch_inverse["semantic_edits"]} == {("args",), ("stdin",), ("idempotency_key",)}
    create(P / "REPLAY_LAUNCH.json", enc(launch))
    create(P / "REPLAY_LAUNCH_WHOLE_INVERSE.json", enc(launch_inverse))
    resource_start = b"\nneed(sys.flags.isolated and sys.flags.no_site"
    resource_end = b"R = {"
    def section(raw):
        a = raw.index(resource_start)
        return raw[a:raw.index(resource_end, a)]
    assert original[:28998] == current[:28998] and section(original) == section(current)
    review = dict(schema="r54.smallint-classify.readonly-wrapper.local-structural-check.v1",
                  status="PASS_EXACT_RESOURCE_WRAPPER_AND_UNCHANGED_READONLY_TAIL",
                  original_wrapper=pin(original), current_wrapper=pin(current), inverse_edits=2,
                  original_definition_prefix=pin(current[:28998]), resource_wrapper=pin(section(current)),
                  launch_metadata_edits=len(launch_inverse["semantic_edits"]),
                  CPU_seconds=600, outer_seconds=600, memory_max_bytes=4294967296, nice=19,
                  full_SOURCE_budget_changed=False, H_process_started=False, readonly_replay_executed=False)
    create(P / "REPLAY_WRAPPER_LOCAL_CHECK.json", enc(review))
    print(json.dumps({k: review[k] for k in ("status", "inverse_edits", "launch_metadata_edits", "CPU_seconds", "outer_seconds")}, sort_keys=True))

if __name__ == "__main__":
    prepare()
