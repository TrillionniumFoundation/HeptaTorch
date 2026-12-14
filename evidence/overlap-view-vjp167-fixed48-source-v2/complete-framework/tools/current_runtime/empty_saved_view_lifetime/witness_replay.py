#!/usr/bin/env python3
"""Replay the eight preserved empty-view witnesses on two actual successor builds."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9"
IMAGE = "cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"
ORIGINAL = "2681d8d29ede911769b566f9edd9ebd8b483be289cc11f8cb2cbbc5cd2f428d4"
PROJECT = "a0fe1089e62f2a11fcfb37bddf38a9ddcdb3702f722680f63fe46f4d24d3d3d9"
CONTRACT = "7ee88cbc32b003ee2d2409e350c04ce9ac1e49d175d065b141d10e895216b32e"
REVIEW = "7023fcc8b55f0f928e0fb76595a1b38484996b6e7ea2e7d83a7aaad262d67176"
KERNEL = "e342df09e860491da117568a4a51b0d0f8f02155360e55830d776cfe0b33cd6e"
WIRE = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def read(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "regular canonical input: " + str(path))
    a = path.stat()
    raw = path.read_bytes()
    z = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(a) == fields(z) and a.st_nlink == z.st_nlink == 1,
         "stable singly linked input: " + str(path))
    need(expected is None or sha(raw) == expected, "input identity: " + str(path))
    return raw

def load(path, name, expected=None):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def preflight(build_root, parent_source, out):
    project = load(HERE / "project.py", "empty_saved_witness_project", PROJECT)
    pins = {"source-contract.json": CONTRACT, "source-review.json": REVIEW,
            "saved_live.hepta": KERNEL, "project.py": PROJECT}
    for name, digest in pins.items():
        read(HERE / name, digest)
    root_report_raw = read(build_root / "report.json")
    root_report = json.loads(root_report_raw)
    need(root_report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and root_report["source_sha256"] == SOURCE and root_report["native_sha256"] == IMAGE
         and root_report["functions"] == 938 and root_report["units"] == 17
         and root_report["native_tool_processes"] == 36
         and root_report["all_inputs_unchanged"] is True
         and root_report["actual_result_native_executed"] is False,
         "the actual completed two-cold-build report")
    inputs = json.loads(read(build_root / "input-manifest.json"))["files"]
    for spelling, row in inputs.items():
        raw = read(build_root / row["snapshot"], row["sha256"])
        need(len(raw) == row["bytes"], "every frozen original build input")
    source = read(build_root / "native-1/runtime.hepta", SOURCE)
    need(read(build_root / "native-2/runtime.hepta", SOURCE) == source,
         "two complete cold source files equal")
    proof = json.loads(read(build_root / "candidate/projection.json"))
    need(read(build_root / "candidate/aggregate.hepta", SOURCE) == source
         and proof["source_sha256"] == SOURCE and proof["functions"] == 938
         and proof["parent_sha256"] == sha(read(parent_source)) == project.PARENT,
         "the complete already-executed source inverse is bound to these actual source bytes")
    need(proof == root_report["complete_source_admission"]
         and proof["whole_source_inverse_verified"] is True
         and proof["complete_source_inverse_chain_verified"] is True
         and proof["unchanged_original_threshold_functions"] == 936,
         "full938 source inverse through the exact two-function three-site successor")
    builds = []
    images = []
    for i in (1, 2):
        directory = build_root / ("native-" + str(i))
        report_raw = read(directory / "build.json")
        report = json.loads(report_raw)
        recorded = root_report["build_reports"][i - 1]
        need(recorded == dict(path=str(directory / "build.json"), sha256=sha(report_raw)),
             "physical build report bound to the successful driver")
        need(report["status"] == "PASS_NATIVE_BUILD_ONLY"
             and report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE
             and report["functions"] == 938 and len(report["units"]) == 17
             and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
             and report["result_executable_executed"] is False,
             "fresh full cold build and selected successor identity")
        objects = []
        for unit in report["units"]:
            unit_raw = read(directory / (unit["name"] + ".hepta"), unit["source_sha256"])
            obj = read(directory / (unit["name"] + ".o"), unit["object_sha256"])
            need(len(obj) == unit["object_bytes"]
                 and read(directory / (unit["name"] + ".stderr")) == b"",
                 "complete source/object/compiler stream")
            objects.append(obj)
        request = b"HIACGS01" + struct.pack("<3Q", 17, 4, 0) + b"step"
        request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
        need(read(directory / "link.request.bin") == request, "complete actual linker request")
        image = read(directory / "heptatorch", IMAGE)
        need(len(image) == report["native_bytes"]
             and stat.S_IMODE((directory / "heptatorch").stat().st_mode) == 0o500
             and read(directory / "link.stderr") == b"", "complete cold ELF and linker stderr")
        processes = report["processes"]
        need(len(processes) == 18 and len({p["name"] for p in processes}) == 18
             and all(set(p) == {"elapsed_seconds", "exit_code", "input_bytes", "input_sha256",
                                "name", "started", "stderr_EOF", "stderr_bytes", "stderr_sha256",
                                "stdout_EOF", "stdout_bytes", "stdout_sha256"} for p in processes)
             and all(p["started"] is True and p["exit_code"] == 0
                     and p["stdout_EOF"] is p["stderr_EOF"] is True
                     and p["stderr_bytes"] == 0 for p in processes),
             "every native compiler/linker process and both complete EOFs")
        for unit, p in zip(report["units"], processes[:-1], strict=True):
            need(p["name"] == unit["name"] and p["input_sha256"] == unit["source_sha256"]
                 and p["stdout_sha256"] == unit["object_sha256"]
                 and p["stdout_bytes"] == unit["object_bytes"], "tool source/object binding")
        need(processes[-1]["name"] == "link"
             and processes[-1]["input_sha256"] == sha(request)
             and processes[-1]["stdout_sha256"] == sha(image)
             and processes[-1]["stdout_bytes"] == len(image), "actual link output binding")
        builds.append(report)
        images.append(image)
    need(images[0] == images[1] and builds[0]["units"] == builds[1]["units"],
         "both actual ELF bytes and all17 unit/object identities equal")
    result = dict(schema="heptatorch.empty-saved-view-witness-preflight.v1",
        status="PASS_COMPLETE_TWO_COLD_BUILD_READBACK", source_sha256=SOURCE,
        native_sha256=IMAGE, functions=938, units=17, native_bytes=len(images[0]),
        build_driver_report_sha256=sha(root_report_raw),
        build_reports=root_report["build_reports"], actual_ELF_bytes_equal=True,
        all17_unit_and_object_identities_equal=True, native_tool_processes=36,
        source_inverse=proof, source_inverse_reexecuted_by_witness=False,
        source_inverse_from_completed_cold_build_driver=True,
        compile_process_PIDs_retained_by_original_build_schema=False,
        historical_failure_reclassified=False,
        native_executed_by_preflight=False, torch_executed=False)
    dump(out / "cold-build-readback.json", result)
    return result

def derive(raw, build_root, directory):
    need(sha(raw) == ORIGINAL, "complete frozen original eight-witness source")
    changes = [
        ("isolated_output_directory",
         'O=B/"empty-f32-view-ad-witness-v1";O.mkdir(exist_ok=False)',
         'O=pathlib.Path(' + repr(str(directory)) + ');O.mkdir(exist_ok=False)'),
        ("historical_labels_to_actual_two_cold_builds",
         'for label,build in [("933",B/"empty-f32-view-ad-build-v1/native"),("938",B/"empty-f32-view-ad-build-v1/native")]:',
         'for label,build in [("933",pathlib.Path(' + repr(str(build_root / "native-1"))
         + ')),("938",pathlib.Path(' + repr(str(build_root / "native-2")) + '))]:'),
        ("actual_complete_source",
         'e6690745f87e090e15e1049f03059a7b6bea1601af12de5d6cbf6821d3b487c4', SOURCE),
        ("actual_complete_ELF",
         '83bab7436d315a48728c9ced694827f924b7004bf337bb0c04e2540ab53c5e5f', IMAGE),
        ("explicit_actual_image_label", '"executed_image":"patched938"',
         '"executed_image":"successor938-cold-"+("1" if label=="933" else "2")'),
        ("require_successful_output_release",
         'assert row["after_meta_status"]==row["old_leaky_status"]==row["view_release_status"]',
         'assert row["output_release_status"]==row["after_meta_status"]==row["old_leaky_status"]==row["view_release_status"]'),
        ("accurate_successor_scope",
         '"original_case_prefixes_replayed_on_one_patched938_image":True',
         '"original_case_prefixes_replayed_on_two_fresh938_builds":True,"output_release_success_required":True,"original_failures_reclassified":False'),
    ]
    actual = raw
    edits = []
    for label, before, after in changes:
        before, after = before.encode(), after.encode()
        need(actual.count(before) == 1, "one whole-file derivation site: " + label)
        actual = actual.replace(before, after, 1)
        edits.append(dict(label=label, before=before.decode(), after=after.decode(), count=1))
    inverse = actual
    for row in reversed(edits):
        before, after = row["before"].encode(), row["after"].encode()
        need(inverse.count(after) == 1, "one whole-file inverse site")
        inverse = inverse.replace(after, before, 1)
    need(inverse == raw and sha(inverse) == ORIGINAL, "every original witness byte restored")
    compile(actual, str(directory.parent / "derived-original-witness.py"), "exec",
            dont_inherit=True, optimize=0)
    return actual, dict(schema="heptatorch.empty-saved-view-eight-witness-derivation.v1",
        original_sha256=ORIGINAL, derived_sha256=sha(actual), edits=edits,
        whole_file_inverse_exact=True, original_case_count=8,
        original_command_sequences_preserved=True,
        original_numerical_or_owner_assertions_removed=0, extra_release_assertions=1,
        original_failures_reclassified=False, historical_case_prefixes_are_execution_labels=False,
        historical_prefix_to_actual_build={"933":str(build_root / "native-1"),
                                          "938":str(build_root / "native-2")})

def frames(raw, magic):
    at = 0
    rows = []
    while at < len(raw):
        need(at + 16 <= len(raw), "complete transport frame header")
        tag, size = struct.unpack_from("<8sQ", raw, at)
        need(tag == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             "complete bounded transport frame")
        rows.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), "physical transport EOF")
    return rows

def physical_readback(directory, report, wire):
    need(report["status"] == "PASS_ORIGINAL_EIGHT_EMPTY_VIEW_LIFETIME_WITNESSES"
         and report["cases"] == len(report["rows"]) == 8, "all eight actual rows")
    wanted_names = [f"{label}-{offset}-{int(retain)}" for label in ("933","938")
                    for offset in (1,1 << 30) for retain in (False,True)]
    need([r["name"] for r in report["rows"]] == wanted_names, "original complete case order")
    observed = []
    pids = set()
    for row in report["rows"]:
        home = directory / row["name"]
        transport = json.loads(read(home / "transport.json"))
        request_raw = read(home / "requests.frames.bin")
        response_raw = read(home / "responses.frames.bin")
        requests = frames(request_raw, b"HTOWNR01")
        responses = frames(response_raw, b"HTOWNS01")
        opcodes = [97,41,97,111,13] + ([93] if row["retain"] else []) + [13,3,13,41,41,41,53]
        need(len(requests) == len(responses) == transport["frames"] == len(opcodes)
             and len(transport["rows"]) == len(opcodes)
             and transport["executable_sha256"] == IMAGE and transport["exit_code"] == 0
             and transport["responses_before_stdin_eof"] is True
             and transport["pid"] not in pids, "actual successful distinct witness process and all frames")
        pids.add(transport["pid"])
        for i, (request, response, opcode, frame) in enumerate(
                zip(requests, responses, opcodes, transport["rows"], strict=True), 1):
            need(request[:8] == b"HTORCH03"
                 and struct.unpack_from("<3Q", request, 8) == (1,len(request),0)
                 and struct.unpack_from("<Q", request, 32)[0] == opcode,
                 "the complete original public command sequence")
            status, records = wire.parse(response)
            need(status == 0 and len(records) == 1 and records[0]["opcode"] == opcode
                 and frame == dict(frame=i,pid=transport["pid"],response_bytes=len(response),stdin_open=True),
                 "each actual successful response and complete transport record")
        need(row["output_release_status"] == 0, "output release really succeeded")
        for label, filename in (("before","before"),("after","after"),
                                ("after_lookup","after-lookup"),("terminal","terminal")):
            raw = read(home / (filename + ".owner.bin"))
            need(len(raw) == row[label]["bytes"] and sha(raw) == row[label]["sha256"],
                 "every original physical owner snapshot")
        observed.append(dict(name=row["name"],pid=transport["pid"],frames=len(opcodes),
            request_bytes=len(request_raw),request_sha256=sha(request_raw),
            response_bytes=len(response_raw),response_sha256=sha(response_raw),
            transport_sha256=sha(read(home / "transport.json")),
            native_stdout_and_stderr_EOF_asserted_by_frozen_finish=True,
            frozen_transport_client_sha256=CLIENT))
    need(sum(r["frames"] for r in observed) == 100, "original eight-witness100-frame denominator")
    return observed

def source_inventory(modules):
    found, visited = {}, set()
    def visit(value):
        if not isinstance(value, types.ModuleType) or id(value) in visited:
            return
        visited.add(id(value))
        spelling = getattr(value, "__file__", None)
        if not spelling:
            return
        path = Path(spelling).absolute()
        try:
            path.relative_to(ROOT)
        except ValueError:
            return
        if path.suffix != ".py":
            return
        found[path] = read(path)
        for child in vars(value).values():
            if isinstance(child, types.ModuleType):
                visit(child)
    for module in modules:
        visit(module)
    return found

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-root",required=True,type=Path)
    p.add_argument("--parent-source",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a = p.parse_args()
    need(__debug__ and not sys.flags.optimize, "all witness assertions enabled")
    for name in ("build_root","parent_source","output"):
        setattr(a,name,getattr(a,name).absolute())
    a.output.mkdir(parents=True,exist_ok=False)
    original_path = HERE.parent / "empty_f32_view_ad_lifetime/witness_replay.py"
    try:
        cold = preflight(a.build_root,a.parent_source,a.output)
        wire = load(ROOT / "tests/integer_tensor_review/wire/protocol.py","empty_saved_readback_wire",WIRE)
        read(ROOT / "tests/integer_tensor_review/wire/owner_client.py",CLIENT)
        layout = load(ROOT / "tools/current_runtime/opt_in_round_strided/qualify.py",
                      "empty_saved_bound_dependency_loader",
                      "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196")
        dependencies = layout.dependencies(ROOT)
        sys.path.insert(0,str(ROOT / "tests"))
        import half_logical.native as owner_module
        read(Path(owner_module.__file__),"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
        bound = source_inventory([wire,layout,owner_module,*dependencies.values(),*list(sys.modules.values())])
        for path in (Path(__file__).resolve(),original_path,HERE / "project.py",
                     HERE / "source-contract.json",HERE / "source-review.json",HERE / "saved_live.hepta"):
            bound[path] = read(path)
        frozen = a.output / "source-inputs"; frozen.mkdir()
        manifest = {}
        for path,raw in bound.items():
            dest = frozen / (sha(raw)+".bin")
            if not dest.exists():
                dest.write_bytes(raw);dest.chmod(0o400)
            manifest[str(path)] = dict(bytes=len(raw),sha256=sha(raw),snapshot=str(dest.relative_to(a.output)))
        dump(a.output / "source-input-manifest.json",manifest)
        original = read(original_path,ORIGINAL)
        derived, proof = derive(original,a.build_root,a.output / "cases")
        (a.output / "derived-original-witness.py").write_bytes(derived)
        dump(a.output / "whole-file-derivation.json",proof)
        namespace = dict(__name__="empty_saved_original_eight_successor",
                         __file__=str(a.output / "derived-original-witness.py"))
        exec(compile(derived,namespace["__file__"],"exec",dont_inherit=True,optimize=0),namespace)
        report_raw = read(a.output / "cases/report.json")
        report = json.loads(report_raw)
        processes = physical_readback(a.output / "cases",report,wire)
        for path,raw in bound.items():
            need(read(path) == raw,"every executed observer/helper input unchanged")
        need(read(a.build_root / "native-1/heptatorch",IMAGE)
             == read(a.build_root / "native-2/heptatorch",IMAGE),"both actual native images unchanged")
        result = dict(schema="heptatorch.empty-saved-view-original-eight-witnesses.v1",
            status="PASS_ORIGINAL_EIGHT_EMPTY_VIEW_LIFETIME_WITNESSES",cases=8,frames=100,
            source_sha256=SOURCE,native_sha256=IMAGE,actual_native_processes=8,
            both_actual_cold_images_executed=True,cold_build_readback=cold,
            original_witness_sha256=ORIGINAL,original_case_order_and_commands_preserved=True,
            whole_file_inverse_exact=True,output_release_success_required=True,
            original_report_sha256=sha(report_raw),processes=processes,
            source_inputs=manifest,all_source_inputs_unchanged=True,
            native_executed=True,torch_executed=False,original_failures_reclassified=False,
            public_tensor_requests_only=True,process_memory_writes=False,
            owner_observer="unchanged bounded own-child owner snapshot reader",
            broad_autograd_or_full_pytorch_qualification=False)
        dump(a.output / "report.json",result)
        print(json.dumps(dict(status=result["status"],cases=8,frames=100,
            source_sha256=SOURCE,native_sha256=IMAGE,report_sha256=sha(read(a.output / "report.json"))),
            sort_keys=True),flush=True)
        return 0
    except BaseException as error:
        dump(a.output / "failure.json",dict(status="FAIL",exception=type(error).__name__,
            message=str(error),traceback=traceback.format_exc(),original_failures_reclassified=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
