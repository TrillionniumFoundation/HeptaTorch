#!/usr/bin/env python3
"""Finite native opcode230 differential with complete retained transport.

This development harness never imports Torch, interprets HIA, writes child
memory, changes inherited gates or treats old-image evidence as execution.
"""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
import signal
from pathlib import Path
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/rankn_int32_logical_v1/observer.py": "b3c2e3b6467041e9dd5985f0a469ba040efdbbdec19388a62fc0f6ddea6a3024",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/unified_owned_sgd_v1/gate_support.py": "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


inputs = module(HERE/"cases.py", "logical230_inputs")


def words(raw):
    need(len(raw) % 8 == 0, "complete little-endian words")
    return struct.unpack("<"+"Q"*(len(raw)//8), raw)


def bind_build(directory, binary):
    report_raw = (directory/"candidate.json").read_bytes()
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.nested-options-int32.cold-build.v1"
         and report["status"] == "PASS_NESTED_OPTIONS_INT32_NATIVE_BUILD_ONLY" and report["functions"] == 2360
         and report["repository_source_constructor_files_modified"] is False
         and report["inherited_factory_paths_extended"] is True
         and report["native_dataflow_functions_changed"] == 4
         and report["native_dataflow_literal_edits"] == 5
         and report["native_fill_changed_functions"] == 1
         and report["native_fill_private_functions"] == 3
         and report["original_six_dtype_full_same_image_regressions_required"] is True and report["all_inputs_unchanged"],
         "successful explicit logical230 cold build")
    need(binary == directory/"native/heptatorch", "execute the produced build image")
    native_root = directory/"native"
    build_raw = (native_root/"build.json").read_bytes()
    build = json.loads(build_raw)
    need(identity(build_raw) == report["cold_builds"][0]["build_report"], "outer receipt binds native build")
    image = identity(binary.read_bytes())
    need(image == report["cold_builds"][0]["native"] and image == {"sha256": build["native_sha256"], "bytes": build["native_bytes"]},
         "complete executed image equals linked image")
    need(build["schema"] == "heptatorch.complete-runtime-build.v1"
         and build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["objects_reused"] is False and build["all_inputs_unchanged"] is True
         and build["link_exit"] == 0 and build["functions"] == build["complete_core_bodies_matched"] == report["functions"],
         "complete fresh native compilation")
    source = (native_root/"runtime.hepta").read_bytes()
    need(sha(source) == build["source_sha256"] == report["source_sha256"]
         and source == (directory/"composed/aggregate.hepta").read_bytes(), "complete compiled HIA source")
    admission_raw = (directory/"composed/source-admission.json").read_bytes()
    admission = json.loads(admission_raw)
    need(admission["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES" and admission["functions"] == report["functions"]
         and admission["complete_parent_inverse"] and not admission["inherited_opcode_collisions"]
         and admission["source_sha256"] == sha(source)
         and admission["parent_functions"] == 2345
         and admission["parent"]["sha256"] == "f68cb81800bde1054ef55720ff374e2f8def42c2c3ec6873570325fb924a1923"
         and admission["complete_original_int32_donor_inverse"]
         and admission["complete_original_indices2313_inverse"]
         and admission["complete_independent_triangle_source_inverse"]
         and admission["all_complete_receiving_and_donor_admissions_reexecuted"]
         and admission["complete_final_dataflow_parent_inverse"]
         and admission["complete_final_to_original2345_source_inverse"]
         and admission["general_Int32_constructor_source_admitted"]
         and admission["Int32_logical_source_admitted"]
         and admission["complete_final_fill_parent_inverse"]
         and admission["complete_final_fill_to_original2345_source_inverse"]
         and admission["private_Int32_fill_source_admitted"]
         and admission["native_fill_changed_functions"] == 1
         and admission["native_fill_private_functions"] == 3,
         "complete source admission matches an exact admitted parent")
    manifest_raw = (native_root/"manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    need(sha(manifest_raw) == build["manifest_sha256"]
         and manifest["runtime"]["sha256"] == sha(source), "complete compiled manifest")
    units = {row["name"]: row for row in build["units"]}
    declared = {row["name"]: row for row in manifest["units"]}
    processes = {row["name"]: row for row in build["processes"]}
    need(len(units) == build["units_planned"] == len(declared)
         and set(units) == set(declared) and set(processes) == set(units)|{"link"}
         and len(processes) == len(build["processes"]), "all real compile/link processes")
    for process in processes.values():
        need(process["started"] and process["exit_code"] == 0 and process["stderr_bytes"] == 0
             and process["stdout_EOF"] and process["stderr_EOF"], "native process exit and EOF")
    for name, unit in units.items():
        source_unit, obj = (native_root/(name+".hepta")).read_bytes(), (native_root/(name+".o")).read_bytes()
        process = processes[name]
        need(sha(source_unit) == unit["source_sha256"] == declared[name]["sha256"] == process["input_sha256"]
             and len(source_unit) == process["input_bytes"], "exact compiled source unit "+name)
        need(sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"]
             and (native_root/(name+".stderr")).read_bytes() == b"", "exact freshly compiled object "+name)
    link = processes["link"]
    link_raw = (native_root/"link.request.bin").read_bytes()
    need(sha(link_raw) == link["input_sha256"] and len(link_raw) == link["input_bytes"]
         and link["stdout_sha256"] == image["sha256"] and link["stdout_bytes"] == image["bytes"]
         and (native_root/"link.stderr").read_bytes() == b"", "complete linked transaction")
    need(build["compiler_sha256"] == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
         and build["linker_sha256"] == "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
         "fixed native compiler and 16MiB linker")
    for path, expected in report["inputs"].items():
        need(identity(Path(path).read_bytes()) == expected, "rechecked build input "+path)
    return dict(report_sha256=sha(report_raw), native_build_sha256=sha(build_raw),
                source_admission_sha256=sha(admission_raw), source_sha256=sha(source),
                native=image, functions=report["functions"], units=len(units), cold_build=True)


def bind_reference(directory):
    report_raw = (directory/"report.json").read_bytes()
    report = json.loads(report_raw)
    packed = (directory/"observations.jsonl.gz").read_bytes()
    raw = gzip.decompress(packed)
    need(report["schema"] == "heptatorch.rankn-logical230.reference.v1"
         and report["status"] == "PASS_PINNED_TORCH_REFERENCE"
         and identity(packed) == report["observations_archive"] and identity(raw) == report["observations"],
         "complete actual reference observations")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["complete_installed_members_unchanged"] and report["installed_members"] == 12567,
         "actual fixed official Torch and all installed members")
    need((directory/"installed-before.json").read_bytes() == (directory/"installed-after.json").read_bytes(),
         "retained immutable-member census unchanged")
    capture_raw = (directory/"capture-process.json").read_bytes()
    capture = json.loads(capture_raw)
    stdout, stderr = (directory/"capture.stdout").read_bytes(), (directory/"capture.stderr").read_bytes()
    need(capture["started"] and capture["exit_code"] == 0 and not capture["timed_out"]
         and capture["stdout_EOF"] and capture["stderr_EOF"] and stderr == b""
         and capture["stdout"] == identity(stdout) and capture["stderr"] == identity(stderr)
         and json.loads(stdout.splitlines()[-1]) == report, "actual reference child clean complete capture")
    need(capture["producer"] == identity((HERE/"reference.py").read_bytes()), "exact actual reference producer")
    for path, pin in report["inputs"].items():
        need(identity(Path(path).read_bytes()) == {key:pin[key] for key in ("bytes", "sha256")},
             "unchanged reference input "+path)
    rows = [json.loads(line) for line in raw.splitlines()]
    expected = inputs.cases()
    need([row["input"] for row in rows] == expected and len(rows) == report["cases"] == 568
         and inputs.digest(expected) == report["cases_sha256"], "complete finite physical recipe population")
    grad_raw = (directory/"grad-observations.json").read_bytes()
    grad_rows = json.loads(grad_raw)
    need(identity(grad_raw)==report["grad_observations"]
         and [row["input"] for row in grad_rows]==inputs.grad_input_cases()
         and len(grad_rows)==report["grad_input_cases"]==5
         and inputs.digest(inputs.grad_input_cases())==report["grad_cases_sha256"],"complete grad-input reference")
    return rows, dict(report_sha256=sha(report_raw), observations_sha256=sha(raw),
        grad_observations_sha256=sha(grad_raw), grad_input_cases=5,
        process_sha256=sha(capture_raw), cases=len(rows), cases_sha256=inputs.digest(expected))

def input_witness(memory, handle):
    """All input-owned bytes, excluding unrelated global allocator metadata."""
    public = memory.row(1, handle)
    node = memory.node(public[6])
    data_row, data = memory.storage(node[27])
    result = dict(public=list(public), descriptor=list(node), data_row=list(data_row),
                  data_hex=data.hex(), version_row=list(memory.row(3, node[28])))
    if node[0] > 4:
        hold = memory.row(6, node[13])
        row, geometry = memory.storage(hold[2])
        result.update(geometry_hold=list(hold), geometry_storage=list(row), geometry_hex=geometry.hex())
    return result



class Run:
    def __init__(self, wire, observe, binary, directory):
        self.wire, self.observe = wire, observe
        self.path = directory
        directory.mkdir()
        self.session = wire.Session(binary, directory=directory / "transport")
        self.frames, self.owners, self.structural = [], [], []
        self.rollback_bytes = self.readonly_bytes = 0

    def owner(self, label, persist=False):
        state = self.session.owner()
        if persist:
            digest = sha(state["bytes"])
            root = self.path / "owners"
            root.mkdir(exist_ok=True)
            target = root / (digest + ".bin.gz")
            if not target.exists():
                target.write_bytes(gzip.compress(state["bytes"], compresslevel=1, mtime=0))
            self.owners.append(dict(label=label, frame=self.session.frames, pointer=state["pointer"],
                                    length=state["length"], sha256=digest, file="owners/"+target.name))
        return state

    def call(self, commands, *, label, error=0, readonly=False):
        before = self.owner(label+"-before", True) if error or readonly else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, result = self.wire.parse(response)
        item = dict(frame=self.session.frames, label=label, expected_status=error, observed_status=status,
                    commands=len(commands), request_sha256=sha(request), response_sha256=sha(response))
        self.frames.append(item)
        need(status == error, (label, "status", status, error))
        if error or readonly:
            after = self.owner(label+"-after", True)
            need(before["length"] == after["length"] and before["bytes"] == after["bytes"],
                 (label, "complete Owner bytes unchanged"))
            if error:
                need(before == after and not result, (label, "rollback retains exact committed Owner"))
                self.rollback_bytes += before["length"]
            else:
                self.readonly_bytes += before["length"]
            item.update(owner_before_sha256=sha(before["bytes"]), owner_after_sha256=sha(after["bytes"]),
                        owner_length=before["length"], rollback=bool(error), readonly=readonly)
        if not error:
            need(len(result) == len(commands) and [r["opcode"] for r in result] == [c[0] for c in commands],
                 (label, "complete result count and opcode order"))
        return result

    def create(self, row):
        geometry, data = inputs.geometry(row), bytes.fromhex(row["physical_hex"])
        return (147, 1, 1, self.wire.Payload(geometry), len(geometry), self.wire.Payload(data), len(data), 0)

    def alias(self, handle, row):
        geometry = inputs.geometry(row)
        return (147, 1, 6, handle, self.wire.Payload(geometry), len(geometry), 0, 0)

    def metadata(self, query, read, handle, expected, label):
        q = words(query["payload"])
        rank, width = len(expected["shape"]), expected["width"]
        need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle,
             (label, "query/read real handle"))
        need(len(q) == 14+2*rank and q[:6] ==
             (1, expected["dtype"], rank, expected["numel"], expected["offset"],
              expected["storage_bytes"]//width), (label, "dtype, dimensions and extent"))
        need(q[8:12] == (0, 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]
             and list(q[14+rank:]) == expected["strides"], (label, "geometry and noAD/version"))
        need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
             (label, "public Tensor/Storage/Version kinds"))
        need((q[12] == q[13] == 0) if rank <= 4 else
             ((q[12] >> 24 & 255) == 6 and q[13] == 64+16*rank), (label, "geometry owner"))
        need(read["payload"].hex() == expected["logical_hex"], (label, "actual Torch logical bytes"))
        return q

    def save(self):
        (self.path / "observations.json").write_text(json.dumps(dict(frames=self.frames, owners=self.owners,
            structural=self.structural, rollback_bytes=self.rollback_bytes, readonly_bytes=self.readonly_bytes),
            indent=2, sort_keys=True)+"\n")

    def finish(self):
        self.session.finish()
        self.save()

    def failure(self):
        self.save()
        if self.session.poll() is None:
            self.session.close_input()
            until = time.monotonic()+5
            while self.session.poll() is None and time.monotonic() < until:
                time.sleep(.001)
            if self.session.poll() is None:
                os.kill(self.session.pid,signal.SIGKILL)
                os.waitpid(self.session.pid,0)
                self.session.exit_code=-signal.SIGKILL
        return self.session.poll()


def numerical_case(run, reference):
    row, wire = reference["input"], run.wire
    label = row["id"]
    selected = (len(row["shape"]) in (0, 5, 64) and row["layout"] == "dense" and row["pattern"] == "mixed") or row["layout"] == "all-words-vector"
    created = run.call([run.create(row), (147,1,2,wire.reference(1)), (147,1,3,wire.reference(1))],
                       label=label+"-create")
    create_frame = run.session.frames
    handle = created[0]["value"]
    source_q = run.metadata(created[1], created[2], handle, reference["source"], label+"-input")
    before = run.owner(label+"-before", selected)
    memory = run.observe.Memory(before["bytes"])
    witness = input_witness(memory, handle)
    source = memory.tensor(handle)
    need(source["dtype"] == row["dtype"] and source["physical_hex"] == row["physical_hex"],
         (label, "original complete native physical input"))
    commands = []
    for reduction in reference["reductions"]:
        ordinal = len(commands)+1
        commands += [(230,1,reduction["action"],handle), (147,1,2,wire.reference(ordinal)),
                     (147,1,3,wire.reference(ordinal))]
    commands += [(147,1,2,handle), (147,1,3,handle)]
    returned = run.call(commands, label=label+"-reductions")
    reduce_frame = run.session.frames
    handles, outputs = [], []
    for i, reduction in enumerate(reference["reductions"]):
        value, query, read = returned[3*i:3*i+3]
        need(value["opcode"] == 230 and not value["payload"], "logical230 result schema")
        q = run.metadata(query, read, value["value"], reduction["result"], label+"-"+reduction["name"])
        handles.append(value["value"])
        outputs.append(dict(handle=value["value"], storage=q[6], version=q[7], action=reduction["action"],
                            dtype=q[1], logical_hex=read["payload"].hex()))
    need(run.metadata(returned[-2], returned[-1], handle, reference["source"], label+"-after") == source_q,
         "all input query fields unchanged")
    after = run.owner(label+"-after", selected)
    memory = run.observe.Memory(after["bytes"])
    need(input_witness(memory, handle) == witness, "every input-owned byte unchanged")
    for output, reduction in zip(outputs, reference["reductions"]):
        actual = memory.tensor(output["handle"])
        for field in ("dtype","shape","strides","offset","numel","width","logical_hex","storage_bytes","version","requires_grad","is_view"):
            need(actual[field] == reduction["result"][field], (label, "physical result", field))
    for field, original in (("handle",handle),("storage",source_q[6]),("version",source_q[7])):
        values = [output[field] for output in outputs]
        need(len(set(values)) == 3 and original not in values, (label, "independent result "+field))
    run.call([(147,1,5,handle)], label=label+"-release-input")
    release_input_frame = run.session.frames
    survivors = run.call([command for h in handles for command in ((147,1,2,h),(147,1,3,h))],
                         label=label+"-results-survive")
    survive_frame = run.session.frames
    for i, (h,reduction) in enumerate(zip(handles, reference["reductions"])):
        run.metadata(survivors[i*2], survivors[i*2+1], h, reduction["result"], label+"-surviving")
    released = run.call([(147,1,5,h) for h in handles], label=label+"-release-results")
    need(all(value["value"] == 1 and not value["payload"] for value in released), "release every result")
    final = run.owner(label+"-released", selected)
    last = run.observe.Memory(final["bytes"])
    need(last.live_tensor_count() == 0 and not last.geometry_holds(), "all Tensor and geometry owners reclaimed")
    result = dict(id=label, status="PASS", batch=run.path.name, input_handle=handle, outputs=outputs,
        create_frame=create_frame, reduce_frame=reduce_frame, release_input_frame=release_input_frame,
        survive_frame=survive_frame, release_frame=run.session.frames,
        input_regions_before_sha256=inputs.digest(witness),
        input_regions_after_sha256=inputs.digest(input_witness(memory,handle)),
        structural_owner_archive=selected)
    if selected:
        result.update(before_owner_sha256=sha(before["bytes"]), after_owner_sha256=sha(after["bytes"]),
                      released_owner_sha256=sha(final["bytes"]))
        run.structural.append(result)
    return result


def lifetime_case(run, reference):
    wire, row = run.wire, reference["input"]
    label = "lifetime-"+row["id"]
    source = run.call([run.create(row)], label=label+"-source")[0]["value"]
    alias = run.call([run.alias(source,inputs.alias_recipe(row))], label=label+"-alias")[0]["value"]
    before = run.observe.Memory(run.owner(label+"-both-live",True)["bytes"])
    a,b = before.tensor(source),before.tensor(alias)
    need(a["storage"] == b["storage"] and a["version_handle"] == b["version_handle"]
         and a["geometry_hold"] != b["geometry_hold"], "alias shares data/version with separate rank64 geometry")
    run.call([(147,1,5,source)], label=label+"-release-source")
    for action in inputs.ACTIONS:
        run.call([(230,1,action,source)], label=label+f"-stale-source-{action}",error=1)
    returned = run.call([(147,1,2,alias),(147,1,3,alias)],label=label+"-alias-survives",readonly=True)
    run.metadata(*returned,alias,reference["alias"],label+"-alias")
    witness = input_witness(run.observe.Memory(run.owner(label+"-before-reducing-alias",True)["bytes"]),alias)
    commands = []
    for reduction in reference["reductions"]:
        ordinal = len(commands)+1
        commands += [(230,1,reduction["action"],alias),(147,1,2,wire.reference(ordinal)),
                     (147,1,3,wire.reference(ordinal))]
    returned = run.call(commands,label=label+"-reduce-alias")
    handles = []
    for i,reduction in enumerate(reference["reductions"]):
        value,query,read = returned[i*3:i*3+3]
        handles.append(value["value"])
        run.metadata(query,read,value["value"],reduction["result"],label+"-result")
    after = run.observe.Memory(run.owner(label+"-after-reducing-alias",True)["bytes"])
    need(witness == input_witness(after,alias),"surviving alias input completely unchanged")
    run.call([(147,1,5,alias)],label=label+"-release-last-input")
    scalar = dict(dtype=1,shape=[],strides=[],offset=0,storage_elements=1)
    output_alias = run.call([run.alias(handles[0],scalar)],label=label+"-output-alias")[0]["value"]
    run.call([(147,1,5,handles[0])],label=label+"-release-output-base")
    returned = run.call([(147,1,2,output_alias),(147,1,3,output_alias)],label=label+"-output-alias-survives",readonly=True)
    run.metadata(*returned,output_alias,reference["reductions"][0]["result"],label+"-surviving-output-alias")
    run.call([(147,1,5,h) for h in handles[1:]+[output_alias]],label=label+"-release-all")
    final = run.observe.Memory(run.owner(label+"-final",True)["bytes"])
    need(final.live_tensor_count()==0 and not final.geometry_holds(),"lifetime owners reclaimed")
    run.structural.append(dict(id=label,status="PASS",source=source,alias=alias,outputs=handles,output_alias=output_alias))


def refusal_cases(run, sample):
    wire = run.wire
    source = run.call([run.create(sample["input"])],label="refusal-source")[0]["value"]
    query = run.call([(147,1,2,source)],label="refusal-query")[0]
    q = words(query["payload"])
    for version in (0,2,inputs.MASK):
        run.call([(230,version,1,source)],label=f"version-{version}",error=7)
    for action in (0,4,inputs.MASK):
        run.call([(230,1,action,source)],label=f"action-{action}",error=7)
    for index in range(4,8):
        for value in (1,inputs.MASK):
            command = [230,1,1,source,0,0,0,0]
            command[index] = value
            run.call([command],label=f"reserved-{index}-{value}",error=7)
    for action in inputs.ACTIONS:
        for index,bad in enumerate((0,inputs.MASK,q[6],q[7],q[12],wire.reference(1))):
            run.call([(230,1,action,bad)],label=f"bad-handle-{action}-{index}",error=1)
    for label,command in (
        ("version-before-handle",(230,0,1,0)),
        ("action-before-handle",(230,1,0,0)),
        ("reserved-before-handle",(230,1,1,0,1))):
        run.call([command],label=label,error=7)
    run.call([(230,1,1,wire.reference(2)),run.create(sample["input"])],label="forward-result-reference",error=1)
    leaf = run.call([wire.tensor((2,),(2,-3),requires=1)],label="gradient-leaf")[0]["value"]
    for label,commands,error in (
        ("allocated-result",[(230,1,1,source),(230,1,0,source)],7),
        ("allocated-and-released-result",[(230,1,1,source),(147,1,5,wire.reference(1)),(230,1,1,0)],1),
        ("released-input",[(147,1,5,source),(230,1,1,source)],1),
        ("new-rank64-input",[run.create(sample["input"]),(230,1,2,wire.reference(1)),(230,2,1,source)],7),
        ("new-detached-alias",[run.alias(source,inputs.alias_recipe(sample["input"])),
                               (230,1,3,wire.reference(1)),(230,1,0,source)],7),
        ("mutated-gradient-leaf",[(12,leaf,0,wire.bits(9)),(230,1,3,source),(230,1,0,source)],7)):
        run.call(commands,label="late-rollback-"+label,error=error)
    returned = run.call([(147,1,2,source),(147,1,3,source)],label="refusal-source-survives",readonly=True)
    run.metadata(*returned,source,sample["source"],"refusal-source")
    run.call([(147,1,5,leaf),(147,1,5,source)],label="refusal-cleanup")
    last = run.observe.Memory(run.owner("refusal-cleaned",True)["bytes"])
    need(last.live_tensor_count()==0 and not last.geometry_holds(),"refusal cleanup")
    # The source and the result are both request-local public references.
    returned = run.call([run.create(sample["input"]),(230,1,3,wire.reference(1)),
                         (147,1,2,wire.reference(2)),(147,1,3,wire.reference(2))],
                        label="same-frame-create-reduce-query")
    run.metadata(returned[2],returned[3],returned[1]["value"],sample["reductions"][2]["result"],"same-frame-result")
    run.call([(147,1,5,returned[0]["value"]),(147,1,5,returned[1]["value"])],label="same-frame-cleanup")
    last = run.observe.Memory(run.owner("same-frame-cleaned",True)["bytes"])
    need(last.live_tensor_count()==0 and not last.geometry_holds(),"same-frame cleanup")


def grad_snapshot(memory,handle):
    """Decode admitted grad inputs without the noAD-only observer predicate."""
    public = memory.row(1,handle)
    node = memory.node(public[6])
    rank,dtype = node[0],node[72]
    width = inputs.WIDTH[dtype]
    if rank<=4:
        shape,strides = list(node[12:12+rank]),list(node[16:16+rank])
    else:
        hold = memory.row(6,node[13])
        _,geometry = memory.storage(hold[2])
        geo = words(geometry)
        need(len(geo)==8+2*rank and geo[2]==rank and geo[3]==public[6],"owned grad geometry extent")
        shape,strides = list(geo[8:8+rank]),list(geo[8+rank:])
    _,physical = memory.storage(node[27])
    offset = node[29]//width
    raw = bytearray()
    for coord in itertools.product(*(range(n) for n in shape)):
        at = width*(offset+sum(i*s for i,s in zip(coord,strides)))
        need(0<=at<=len(physical)-width,"every grad-input logical element in Storage")
        raw.extend(physical[at:at+width])
    version = memory.row(3,node[28])
    return dict(dtype=dtype,shape=shape,strides=strides,offset=offset,numel=node[1],width=width,
        logical_hex=raw.hex(),storage_bytes=len(physical),version=version[2],
        requires_grad=bool(node[4]),is_view=bool(node[51]))


def grad_input_case(run,reference):
    row,wire = reference["input"],run.wire
    label = row["id"]
    if row["constructor"]=="legacy-f32":
        raw = bytes.fromhex(row["physical_hex"])
        leaf = run.call([wire.tensor(row["shape"],struct.unpack("<6f",raw),requires=1)],
                        label=label+"-leaf")[0]["value"]
        shape,strides = row["view_shape"],row["view_strides"]
        geometry = struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),
                               *strides,*([0]*(4-len(strides))),row["offset"])
        view = run.call([(111,leaf,wire.Payload(geometry),len(geometry))],
                        label=label+"-view")[0]["value"]
        release_view = (147,1,5,view)
        release_leaf = (147,1,5,leaf)
    else:
        leaf = run.call([run.create(row)],label=label+"-leaf")[0]["value"]
        run.call([(202,1,1,leaf)],label=label+"-requires-grad")
        vr = dict(row,shape=row["view_shape"],strides=row["view_strides"])
        geometry = inputs.geometry(vr)
        view = run.call([(211,1,1,leaf,wire.Payload(geometry),len(geometry),0,0)],
                        label=label+"-view")[0]["value"]
        release_view = (211,1,4,view)
        release_leaf = (211,1,4,leaf)
    before_state = run.owner(label+"-before",True)
    before = run.observe.Memory(before_state["bytes"])
    need(grad_snapshot(before,leaf)==reference["source"]
         and grad_snapshot(before,view)==reference["view"],"actual grad leaf and view metadata/value")
    witnesses = [input_witness(before,h) for h in (leaf,view)]
    leaf_node = before.node(before.row(1,leaf)[6])
    view_node = before.node(before.row(1,view)[6])
    need(leaf_node[27:29]==view_node[27:29] and leaf_node[4] and view_node[4]
         and leaf_node[45]==0 and view_node[51],"shared grad leaf/view data and initially unbound gradient")
    commands = []
    expected = []
    for handle,target in zip((leaf,view),reference["targets"]):
        for reduction in target["reductions"]:
            ordinal = len(commands)+1
            commands += [(230,1,reduction["action"],handle),(147,1,2,wire.reference(ordinal)),
                         (147,1,3,wire.reference(ordinal))]
            expected.append(reduction)
    returned = run.call(commands,label=label+"-reduce-grad-inputs")
    reduce_frame = run.session.frames
    handles = []
    after_state = run.owner(label+"-after",True)
    after = run.observe.Memory(after_state["bytes"])
    need(witnesses==[input_witness(after,h) for h in (leaf,view)],"every original leaf/view/Version/Storage byte unchanged")
    for i,reduction in enumerate(expected):
        value,query,read = returned[i*3:i*3+3]
        run.metadata(query,read,value["value"],reduction["result"],label+"-nondifferentiable-scalar")
        actual = after.tensor(value["value"])
        need(not actual["requires_grad"] and not actual["is_view"] and actual["dtype"] in (1,2),
             "fresh scalar contains no graph or view edge")
        handles.append(value["value"])
    need(len(set(handles))==6,"six distinct fresh grad-input reduction outputs")
    run.call([(147,1,5,h) for h in handles]+[release_view,release_leaf],label=label+"-cleanup")
    final = run.observe.Memory(run.owner(label+"-released",True)["bytes"])
    need(final.live_tensor_count()==0 and not final.geometry_holds(),"grad-input cleanup")
    run.structural.append(dict(id=label,status="PASS",source=leaf,view=view,outputs=handles,
        reduce_frame=reduce_frame,before_owner_sha256=sha(before_state["bytes"]),
        after_owner_sha256=sha(after_state["bytes"]),actual_torch_reference=True))


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    for name,pin in PINS.items():
        need(sha((ROOT/name).read_bytes())==pin,"unchanged existing development helper "+name)
    wire = module(ROOT/"tests/differentiable_view_native_review/protocol.py","logical230_wire")
    observe = module(ROOT/"tests/rankn_int32_logical_v1/observer.py","logical230_observer")
    args.build,args.reference,args.output = args.build.resolve(),args.reference.resolve(),args.output.absolute()
    binary = args.build/"native/heptatorch"
    build_binding = bind_build(args.build,binary)
    rows,reference_binding = bind_reference(args.reference)
    samples = {r["input"]["id"]:r for r in rows}
    args.output.mkdir(parents=True,exist_ok=False)
    sources = {str(path):identity(path.read_bytes()) for path in
               (Path(__file__).resolve(),HERE/"cases.py",HERE/"replay.py",*ADAPTER_SOURCES)}
    binding = dict(build=build_binding,reference=reference_binding,sources=sources,reused_sources=PINS)
    (args.output/"inputs.json").write_text(json.dumps(binding,indent=2,sort_keys=True)+"\n")
    report = dict(schema="heptatorch.rankn-logical230.native.v1",status="RUNNING",
        cases_planned=len(rows),cases_completed=0,native_executed=False,actual_torch_in_native_process=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,runs=[])
    started,active = time.monotonic(),None
    def save():
        report["elapsed_seconds"] = time.monotonic()-started
        (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    save()
    try:
        with (args.output/"results.jsonl").open("x") as stream:
            for offset in range(0,len(rows),24):
                active = Run(wire,observe,binary,args.output/f"batch-{offset//24:03d}")
                report["native_executed"] = True
                for reference in rows[offset:offset+24]:
                    result = numerical_case(active,reference)
                    stream.write(json.dumps(result,sort_keys=True)+"\n")
                    stream.flush()
                    report["cases_completed"] += 1
                active.finish()
                report["runs"].append(dict(name=active.path.name,frames=active.session.frames,exit_code=active.session.exit_code,
                    rollback_bytes=active.rollback_bytes,readonly_bytes=active.readonly_bytes,owners=len(active.owners)))
                active = None
                save()
                print(json.dumps(dict(stage="native",completed=report["cases_completed"],cases=len(rows))),flush=True)
        grad_rows = json.loads((args.reference/"grad-observations.json").read_text())
        for index,reference in enumerate(grad_rows):
            active = Run(wire,observe,binary,args.output/f"grad-input-{index:02d}")
            grad_input_case(active,reference)
            active.finish()
            report["runs"].append(dict(name=active.path.name,frames=active.session.frames,exit_code=active.session.exit_code,
                rollback_bytes=active.rollback_bytes,readonly_bytes=active.readonly_bytes,owners=len(active.owners)))
            active = None
            save()
        active = Run(wire,observe,binary,args.output/"structural")
        for dtype in inputs.WIDTH:
            lifetime_case(active,samples[f"d{dtype}-r64-gapped-mixed"])
        refusal_cases(active,samples["d0-r64-gapped-mixed"])
        active.finish()
        report["runs"].append(dict(name=active.path.name,frames=active.session.frames,exit_code=active.session.exit_code,
            rollback_bytes=active.rollback_bytes,readonly_bytes=active.readonly_bytes,owners=len(active.owners)))
        active = None
        need(bind_build(args.build,binary)==build_binding,"cold build inputs unchanged throughout native test")
        need(bind_reference(args.reference)[1]==reference_binding,"reference unchanged throughout native test")
        for path,pin in sources.items():
            need(identity(Path(path).read_bytes())==pin,"native test source unchanged")
        for name,pin in PINS.items():
            need(sha((ROOT/name).read_bytes())==pin,"development helper unchanged")
        report.update(status="PASS_FINITE_NATIVE_DIFFERENTIAL",finite_gate_passed=True,
            reduction_calls=3*len(rows),grad_input_cases=5,grad_input_reduction_calls=30,lifetimes=7,results=identity((args.output/"results.jsonl").read_bytes()),
            inputs=identity((args.output/"inputs.json").read_bytes()),native=build_binding["native"],
            source_sha256=build_binding["source_sha256"],cases_sha256=reference_binding["cases_sha256"],
            qualified_scope="568 fixed detached inputs plus five F32/Half/BF16 grad leaf/view pairs; all-axis reductions")
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        if active is not None:
            report["failed_child_exit"] = active.failure()
        raise
    finally:
        save()
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
