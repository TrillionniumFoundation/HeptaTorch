#!/usr/bin/env python3
"""Replay every original9,680 wire case and retained reference byte without executing Tensor code.

The existing frozen Leaky capture primitives serialize wire packets and copy
literal layout bytes only. Uncaptured live owner/node and OS-limit predicates
remain original on-site assertions; the separate empty-tail reader owns its
complete physical owner scope.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
R = HERE.parent.parents[2]
V = R / "tools/current_runtime/parameterized_leaky_relu_integration/validation"
PINS = {
    "common.py": "9ad448787c2c586abfbe93d43e2a046b3af7d0e241c9cdfe0620e492be171d87",
    "captures.py": "ed5a745fe1b6ec4f9f120aa17a056476effc415e8e03bd48813911c03fd47a44",
    "leaky_capture.py": "67ff6626e5a4f7ce9007332ac11a270b81682b164d78bc0b7a81cb833500fc17",
}
ORIGINAL = "22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd"
CONTRACT = "d83b34f6fcc85db68cf9182d3b3edc233e3694ba37124d37196fd09cdbea027d"

def module(path, name, digest):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    spec = importlib.util.spec_from_file_location(name,path)
    m = importlib.util.module_from_spec(spec);sys.modules[name] = m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m

common = module(V / "common.py", "common", PINS["common.py"])
captures = module(V / "captures.py", "captures", PINS["captures.py"])
base = module(V / "leaky_capture.py", "threshold_frozen_capture_primitives", PINS["leaky_capture.py"])
need, sha, load, counts = common.need, common.sha, common.load, common.counts

class Reader(common.Reader):
    def checked(self, path):
        p,info = super().checked(path)
        need(info.st_nlink == 1, "single-link evidence file")
        return p,info

def plain(value):
    return json.loads(json.dumps(value))

def words(pattern,size):
    return struct.pack("<" + "I"*size, *(pattern[i%len(pattern)] for i in range(size)))

def case(replay, frozen, parameters, probe, declaration, row):
    d = declaration;name = d["name"]
    shape, strides, offset = tuple(d["shape"]), tuple(d["strides"]), d["offset"]
    requires,direct,size = d["requires_grad"],d["direct"],d["size"]
    threshold,replacement = d["threshold"],d["value"]
    n = math.prod(shape)
    raw = words(parameters.patterns()[d["pattern"]],size)
    if direct:
        if d["family"] == "probe":
            raw = common.gather(raw,shape,strides,offset)
        root_shape,size = shape,n
    else:
        root_shape = (size,)
    x = replay.create(root_shape,raw,requires)
    if direct:
        v = x
    else:
        v = replay.view(x,shape,strides,offset)
        if requires:
            need(replay.run([(93,v)])[0]["value"] == 1, "original retained-input setter")
    before,vm = [replay.meta(h) for h in (x,v)]
    captures.geometry(before,root_shape,probe.dense_strides(root_shape),int(requires),0)
    need(before["storage_bytes"] == len(raw) and before["version"] == 0, "exact original root metadata")
    if not direct:
        captures.geometry(vm,shape,strides,int(requires),offset)
        captures.view_alias(before,vm)
    command = (3,65542,v,threshold,replacement)
    seed_raw = b""
    if frozen.overflow(threshold) or frozen.overflow(replacement):
        replay.error([command],1)
        status,back = "REFUSED","NOT_REACHED"
        error = dict(type="RuntimeError",message="value cannot be converted to type float without overflow")
        need(row["physical"] is None and row["logical"] is None and row["gradient"] is None
             and row["retained_gradient"] is None, "no invented successful overflow reference")
    else:
        status,back,error = "PASS","NOT_REQUESTED",None
        y = replay.run([command])[0]["value"]
        replay.output(y,row,[before,vm],name,shape,requires)
        if requires:
            seed_strides = strides if d["seed_layout"] == "same" else tuple(probe.dense_strides(shape))
            seed_offset = offset if d["seed_layout"] == "same" else 0
            seed_size = (seed_offset+1+sum((s-1)*t for s,t in zip(shape,seed_strides))
                         if n else seed_offset+1)
            seed_raw = words(frozen.MIXED_SEEDS,seed_size)
            g0 = replay.create((seed_size,),seed_raw)
            g = replay.view(g0,shape,seed_strides,seed_offset)
            gm = replay.meta(g)
            captures.geometry(gm,shape,seed_strides,0,seed_offset)
            need(gm["storage_bytes"] == len(seed_raw) and gm["version"] == 0, "complete original strided seed metadata")
            replay.release(g0)
            need(replay.run([(29,y,g)])[0]["value"] == 1, "original successful backward request")
            replay.root_gradient(x,size,row["gradient"],name)
            if not direct:
                replay.retained(v,row["retained_gradient"],name)
            else:
                need(row["retained_gradient"] is None, "direct leaf does not invent retained view")
            need(replay.meta(g) == gm, "original seed geometry/Version survives backward")
            replay.release(g)
            back = "PASS"
        else:
            need(row["gradient"] is None and row["retained_gradient"] is None, "no unrequested gradient capture")
        replay.release(y)
    need(replay.meta(x) == before and replay.meta(v) == vm, "all original input geometry and Version unchanged")
    if not direct:
        replay.release(v)
    replay.release(x)
    expected = dict(name=name,family=d["family"],probe_family=d.get("probe_family"),
        shape=list(shape),geometry=d["geometry"],strides=list(strides),offset=offset,
        threshold_binary64=f"{threshold:016x}",value_binary64=f"{replacement:016x}",
        requires_grad=requires,view=not direct,elements=n,input_sha256=sha(raw),seed_sha256=sha(seed_raw),
        forward_status=status,backward_status=back,oracle_error=error,
        input_unchanged=True,output_fresh=status=="PASS")
    need({key:row[key] for key in expected} == expected, "exact original ordered case fields and literal inputs")
    counts(row["terminal_counts"])

def run(a):
    reader = Reader((R,a.directory,a.build_directory,a.metadata,
                     R.parent/"fixed858/candidate/aggregate.hepta",R.parent/"pytorch-install.json"))
    reader.bind(Path(__file__).resolve())
    for name,digest in PINS.items():
        reader.bind(V/name,digest)
    runtime = R / "tools/current_runtime"
    source_dir = runtime / "parameterized_threshold_f32"
    frozen = load(source_dir/"qualify.py","threshold_matrix_frozen_original",reader,ORIGINAL)
    contract = reader.json(source_dir/"source-contract.json",CONTRACT)
    probe = load(source_dir/"probe_parameters.py","threshold_matrix_frozen_probe",reader,
                 contract["local_inputs"]["probe_parameters.py"])
    parameters = load(runtime/"parameterized_leaky_relu_f32/probe_slope.py",
        "threshold_matrix_frozen_parameters",reader,
        "53728c49bddd456f5db87e58bd6eb8981e3cf6d371f48cfecacdb6dd78b0f8fe")
    layout = load(runtime/"opt_in_round_strided/qualify.py","threshold_matrix_frozen_layout",reader,
        "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196")
    summary = reader.json(a.directory/"successor-report.json",a.expected_report_sha256)
    need(summary["status"] == "PASS_ORIGINAL9680_WITH_EMPTY_TAIL_SUCCESSOR"
         and summary["original9680_executed"] is True, "actual full original matrix success")
    report = reader.json(a.directory/"report.json",summary["report_sha256"])
    need(report["status"] == "PASS"
         and {k:report[k] for k in frozen.EXPECTED_CASES} == frozen.EXPECTED_CASES
         and report["control_counts"] == frozen.EXPECTED_CONTROLS
         and len(report["controls"]) == 158 and report["inherited_empty_high_offset_boundary_closed"] is True,
         "exact original9680 and158 mandatory controls")
    need(report["source_sha256"] == summary["source_sha256"]
         and report["native_sha256"] == summary["native_sha256"], "exact actual source/image")
    reader.digest(a.build_directory/"runtime.hepta",summary["source_sha256"])
    reader.digest(a.build_directory/"heptatorch",summary["native_sha256"])
    common.oracle_claim(report)
    need(report["oracle"] == dict(version="2.15.0+cpu",
         git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",cpu="AVX2",threads=1),
         "same fixed recorded reference version/backend/threads")
    terminal = reader.json(a.metadata/"terminal-status.json")
    need(terminal["job_id"] == a.expected_job_id and terminal["state"] == "succeeded"
         and terminal["exit_code"] == 0 and terminal["output_complete"]
         and terminal["output_durable"] and terminal["terminal_publication_confirmed"],
         "authoritative successful complete outer job")
    process = reader.json(a.metadata/"process.json")
    need(process["exit_code"] == 0 and not process["timed_out"] and process["stdout_EOF"]
         and process["stderr_EOF"] and process["source_unchanged"] and process["python_unchanged"],
         "actual child process completed under the lock")
    for channel in ("stdout","stderr"):
        reader.digest(a.metadata/("child."+channel),process[channel+"_sha256"],process[channel+"_bytes"])
    need(process["stderr_bytes"] == 0,"child stderr empty")
    declared = plain(frozen.matrix(probe,parameters,frozen.geometries(layout)))
    matrix = reader.json(a.directory/"matrix.json",report["matrix_sha256"])
    need(matrix == declared and len(matrix) == 9680, "all original ordered fixture definitions")
    rows = reader.json(a.directory/"cases.json")
    need(len(rows) == 9680, "complete original completed cases")
    index,indexed = common.index_frames(a.directory,reader)
    reader.digest(a.directory/"expected/index.json",report["expected_index_sha256"])
    need(len(index) == len(indexed) == report["expected_frames"] == 26538,
         "all26296 matrix +86 preserved-control +120 new-tail +36 resource reference captures")
    wire,prod,old = captures.helpers(R,reader)
    replay = base.Replay(a.directory,reader,indexed,wire,prod,old,layout,summary["native_sha256"])
    replay.start("native")
    for declaration,row in zip(matrix,rows,strict=True):
        case(replay,frozen,parameters,probe,declaration,row)
    matrix_end = replay.transport.at
    need(len(replay.covered) == 26296 and replay.covered == index[:len(replay.covered)],
         "all26296 matrix reference frames in exact original capture order")
    tail = reader.json(a.directory/"empty-tail/capture.json")
    need(tail["first_native_frame"] > matrix_end and tail["pid"] == replay.transport.meta["pid"],
         "separate physical tail follows all original numerical cases")
    # Every remaining main/resource/predecessor envelope is consumed. The
    # frozen numerical observer and separate tail reader own those semantic
    # predicates; this scanner does not relabel them as independent replays.
    transports = [replay.transport.scan()]
    resource_controls = [r for r in report["controls"] if r["name"] == "actual-allocation-refusal"]
    need(len(resource_controls) == 8, "all eight actual original allocator refusal controls")
    for item in resource_controls:
        directory = a.directory / f"resource-{item['kind']}-{int(item['requires_grad'])}"
        t = common.Transport(directory,reader,summary["native_sha256"])
        detail = t.scan()
        need(detail["error_frame_counts"].get("3") == 1 and item["status"] == 3
             and item["identical_request_recovered"] is True and item["owner_unchanged"] is True,
             "captured real allocator refusal/recovery and original report")
        transports.append(detail)
    predecessor = [r for r in report["controls"] if r["name"] == "predecessor-terminal"]
    need(len(predecessor) == 1, "one separately identified actual933 predecessor")
    t = common.Transport(a.directory/"predecessor-refusal",reader,predecessor[0]["native_sha256"])
    detail = t.scan()
    need(detail["error_frame_counts"] == {"4":16}, "all original16 predecessor refusal frames")
    transports.append(detail)
    need(len(transports) == 10 and len({t["pid"] for t in transports}) == 10,
         "complete10 distinct actual native process receipts")
    for spelling,digest in report["input_pins"].items():
        reader.digest(spelling,digest)
    snapshots = reader.json(a.directory/"successor-source-input-manifest.json")
    for item in snapshots:
        reader.digest(a.directory/item["snapshot"],item["sha256"],item["bytes"])
    reader.recheck()
    common.save(a.output/"read-files.json",reader.records)
    result = dict(schema="heptatorch.threshold9680-capture-readback.v1",
        status="PASS_ORIGINAL9680_CAPTURED_WIRE_AND_AVAILABLE_REFERENCE_BYTES",
        source_sha256=summary["source_sha256"],native_sha256=summary["native_sha256"],
        cases=9680,backward_cases=6952,forward_refusals=1668,retained_view_gradient_cases=1660,
        original_controls_reported=158,transports=transports,
        exactly_reconstructed_main_case_frames=matrix_end,
        all_main_resource_predecessor_streams_through_EOF=True,
        all_original_matrix_requests_reconstructed=True,
        matrix_reference_frames=len(replay.covered),all_reference_frames_hashed=len(index),
        logical_comparisons=replay.logical_comparisons,gradient_comparisons=replay.gradient_comparisons,
        numerical_bytes=replay.numeric_bytes,native_executed_by_readback=False,Torch_executed_by_readback=False,
        host_expected_tensor_arithmetic_performed=False,
        original_fixture_generators_reused_not_independently_rewritten=True,
        complete158_control_semantic_predicate_replay_claimed=False,
        original_live_owner_node_storage_and_RLIMIT_predicates_independently_replayed=False,
        physical_empty_tail_scope_is_separate=True,
        read_files_sha256=sha((a.output/"read-files.json").read_bytes()),read_file_count=len(reader.records),
        complete_archive_verified=False,
        limitation="Every original matrix request and retained numerical reference is replayed; all other envelopes are read to EOF. Unrecorded live owner/node/physical-storage and OS-limit observations remain original source-pinned on-site assertions. The separate tail reader verifies its saved physical owners.")
    common.save(a.output/"report.json",result)
    print(json.dumps(result,sort_keys=True))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","metadata","build-directory","output"):
        p.add_argument("--"+name,required=True,type=lambda x:Path(x).absolute())
    p.add_argument("--expected-report-sha256",required=True)
    p.add_argument("--expected-job-id",required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    try:
        run(a)
    except BaseException:
        common.save(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
            original_numerical_result_reclassified=False))
        raise
if __name__=="__main__":main()
