#!/usr/bin/env python3
"""Strict frozen2632-row Mish matrix with lifecycle and actual resource recovery."""
import argparse
import fcntl
import gc
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback

QUALIFICATION = Path(__file__).resolve().parent
CANDIDATE = QUALIFICATION.parent / "integrated_activation1154_prelu_handle"
BINDING = "e42ea32e9942a0c00c23df9bc04835760fc5679ddd2c97e9bf3e4fa86cbd46a6"
HERE = CANDIDATE.parent / "mish_f32"
ROOT = HERE.parents[2]
PROJECT = json.loads((CANDIDATE / "source-contract.json").read_bytes())["local_inputs"]["project.py"]
CASES = json.loads((HERE / "source-contract.json").read_bytes())["local_inputs"]["cases.py"]
STRICT = "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
SOURCE = json.loads((CANDIDATE / "source-contract.json").read_bytes())["candidate_source_sha256"]
IMAGE = None
BATCH = 16


def load(path, name, expected):
    import hashlib
    raw = Path(path).read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete pinned helper: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def admit(args):
    global IMAGE
    binding = load(QUALIFICATION / "binding.py", "mish1154_handle_complete_source_binding", BINDING)
    qualification_inputs = binding.admit()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
            and Path.cwd().resolve() == ROOT and "torch" not in sys.modules):
        raise ValueError("actual isolated unoptimized fresh reference process")
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / "NO_BYTECODE_CACHE"
    if cache.exists():
        raise ValueError("fresh absent source-cache prefix")
    sys.pycache_prefix = str(cache)
    project = load(CANDIDATE / "project.py", "mish_actual_source", PROJECT)
    strict = load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                  "mish_original_strict_reference_custody", STRICT)
    q = load(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
             "mish_original_capture_and_owners", HELPERS)
    ctx = q.helpers()
    custody = load(ROOT / "tests/pinned_reference_custody.py", "mish_original_wheel_custody", CUSTODY)
    case_module = load(HERE / "cases.py", "mish_fixed2632_inputs", CASES)
    controls = load(HERE / "controls.py", "mish_lifecycle_controls",
                    project.mish_component().contract()["local_inputs"]["controls.py"])
    rows = case_module.cases()
    project.need(len(rows) == 2632 and sum(row["requires_grad"] for row in rows) == 1320,
                 "all2632 input rows and1320 actual first backwards")
    snapshots = args.output / "source-inputs"
    snapshots.mkdir()
    sources = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = strict.read(path, expected)
        digest = project.sha(raw)
        row = dict(bytes=len(raw), sha256=digest, snapshot="source-inputs/" + digest + ".bin",
                   mode=path.stat().st_mode & 0o777)
        project.need(str(path) not in sources or sources[str(path)] == row,
                     "one complete stable byte/mode identity per actual input")
        output = args.output / row["snapshot"]
        if output.exists():
            project.need(output.read_bytes() == raw, "complete duplicate input snapshot bytes")
        else:
            with output.open("xb") as stream:
                stream.write(raw)
            output.chmod(0o400)
        sources[str(path)] = row
        return raw
    for path, raw in qualification_inputs.items():
        project.need(bind(path, project.sha(raw)) == raw, "complete frozen qualification source binding")
    for path, raw in project.verify_inputs().items():
        project.need(bind(path, project.sha(raw)) == raw, "complete inherited source closure")
    profile_module = load(ROOT / "tools/current_runtime/successor_admission/profile.py",
                          "mish_actual_complete_cold_pair", PROFILE)
    profile, physical = profile_module.admit_pair(args.build, args.second_build,
        project.verify_source, expected_build_sha256=(args.expected_first_build_sha256,
                                                     args.expected_second_build_sha256), bind=bind)
    IMAGE = profile["native_sha256"]
    project.need(profile["functions"] == 1154 and profile["source_sha256"] == SOURCE
                 and profile["native_sha256"] == IMAGE
                 and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"],
                 "actual1154 image, both complete cold builds and whole original800 inverse")
    oracle_contract = json.loads(bind(HERE / "oracle-contract.json"))
    project.need(oracle_contract["comparison"]["finite_relative_tolerance"] == 2e-6
                 and oracle_contract["comparison"]["finite_absolute_tolerance"] == 2e-7,
                 "unchanged premeasurement finite tolerances")
    project.need(oracle_contract["cases_sha256"] == CASES
        and oracle_contract["frozen_cases"] == 2632
        and oracle_contract["frozen_backward_cases"] == 1320
        and oracle_contract["frozen_direct_leaf_cases"] == 1184
        and all(oracle_contract["comparison"][key] is True for key in
            ("nan_class_exact","infinity_sign_exact","zero_classification_both_directions_exact",
             "zero_sign_exact","metadata_exact")), "all unchanged frozen Mish requirements")
    for path, raw in q.witness.source_inventory(
            [project, strict, q, custody, case_module, profile_module, *ctx["modules"],
             *list(sys.modules.values())]).items():
        project.need(bind(path, project.sha(raw)) == raw, "every executed repository helper source")
    bind(Path(__file__).resolve(), args.expected_qualifier_sha256)
    bind(HERE / "cases.py", CASES)
    bind(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/cases.py", case_module.ORIGINAL_CASES)
    bind(ROOT / "tests/pytorch_oracle.py", strict.ORACLE)
    bind(ROOT / "compatibility/pytorch-oracle-lock.json", strict.LOCK)
    strict.dump(args.output / "profile.json", profile)
    strict.dump(args.output / "two-cold-admission.json", physical)
    strict.dump(args.output / "source-input-manifest.json", sources)
    strict.dump(args.output / "cases-input.json", rows)
    state = dict(project=project, strict=strict, q=q, ctx=ctx, custody=custody, cache=cache,
                 sources=sources, profile=profile, physical=physical, cases=rows,
                 controls=controls, check_result=check_result, compare=compare)
    gc.collect()
    strict.progress(args.output, "complete-source-and-two-cold-admission", cases=2632, functions=1154)
    return state


def compare(raw, expected, label, counters):
    if len(raw) != len(expected) or len(raw) % 4:
        raise AssertionError((label, "complete F32 word count", len(raw), len(expected)))
    for index in range(0, len(raw), 4):
        a_bits = struct.unpack_from("<I", raw, index)[0]
        b_bits = struct.unpack_from("<I", expected, index)[0]
        actual = struct.unpack_from("<f", raw, index)[0]
        wanted = struct.unpack_from("<f", expected, index)[0]
        counters["words"] += 1
        if math.isnan(actual) or math.isnan(wanted):
            if not (math.isnan(actual) and math.isnan(wanted)):
                raise AssertionError((label,index//4,"NaN classification",hex(a_bits),hex(b_bits)))
            counters["NaN_classification"] += 1
        elif math.isinf(actual) or math.isinf(wanted):
            if actual != wanted:
                raise AssertionError((label,index//4,"infinity sign/classification",hex(a_bits),hex(b_bits)))
            counters["infinity"] += 1
        elif actual == 0.0 or wanted == 0.0:
            if a_bits != b_bits:
                raise AssertionError((label,index//4,"zero sign",hex(a_bits),hex(b_bits)))
            counters["zero_sign"] += 1
        else:
            difference = abs(actual-wanted)
            limit = 2e-7 + 2e-6 * abs(wanted)
            if difference > limit:
                raise AssertionError((label,index//4,"frozen finite tolerance",hex(a_bits),hex(b_bits),
                                      difference,limit))
            counters["finite"] += 1
            counters["max_absolute_error"] = max(counters["max_absolute_error"],difference)
            if wanted:
                counters["max_relative_error"] = max(counters["max_relative_error"],difference/abs(wanted))


def observe(torch, strict, spec):
    root = strict.tensor(torch, bytes.fromhex(spec["root_hex"])).reshape(spec["root_shape"]).clone()
    root.requires_grad_(bool(spec["requires_grad"]))
    view = root if spec["direct_leaf"] else torch.as_strided(
        root, spec["shape"], spec["input_strides"], spec["input_offset"])
    seed_root = strict.tensor(torch, bytes.fromhex(spec["seed_root_hex"]))
    seed = torch.as_strided(seed_root, spec["shape"], spec["seed_strides"], 0)
    output = torch.nn.functional.mish(view)
    result = dict(index=spec["index"], direct_leaf=bool(spec["direct_leaf"]),
                  input=strict.snapshot(view), seed=strict.snapshot(seed),
                  output=strict.snapshot(output))
    if spec["direct_leaf"] and (view is not root or not root.is_leaf):
        raise AssertionError("frozen direct leaves must remain leaves in the actual oracle")
    if spec["requires_grad"]:
        contribution, = torch.autograd.grad(output, view, seed, retain_graph=True)
        view.retain_grad()
        output.backward(seed)
        result.update(contribution=strict.snapshot(contribution),
                      root_gradient=strict.snapshot(root.grad), retained_gradient=strict.snapshot(view.grad))
    if strict.logical_raw(root).hex() != spec["root_hex"] or root._version != 0 or view._version != 0:
        raise AssertionError("actual Torch input bytes and shared version must remain unchanged")
    return result


def check_result(state, native, handle, expected, label, counters, fresh_from=()):
    ctx, project = state["ctx"], state["project"]
    meta = ctx["prod"].meta(ctx["wire"], native, handle)
    rank = len(expected["shape"])
    project.need(meta["rank"] == rank and meta["numel"] == expected["numel"]
        and meta["shape"][:rank] == expected["shape"] and meta["strides"][:rank] == expected["strides"]
        and all(meta[key] == expected[key] for key in
                ("storage_offset","storage_bytes","version","requires_grad")),
        "complete dtype/shape/stride/offset/storage/version/gradient metadata: " + label)
    physical, node = ctx["prod"].physical(native, ctx["Memory"], handle, meta)
    project.need(node[72] == 0, "actual F32 result descriptor")
    logical = native.run([(98,handle,0,expected["numel"])])[0]
    project.need(logical["value"] == expected["numel"], "complete actual result length")
    compare(physical,bytes.fromhex(expected["physical_hex"]),label+"-physical",counters)
    compare(logical["payload"],bytes.fromhex(expected["logical_hex"]),label+"-logical",counters)
    for old in fresh_from:
        project.need(meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"],
                     "fresh independent native Storage and Version")
    return dict(metadata=meta,physical_hex=physical.hex(),logical_hex=logical["payload"].hex(),
                graph_operation=node[5], graph_parents=list(node[6:8]))


def execute(state, native, spec, expected, counters):
    ctx, strict, project = state["ctx"], state["strict"], state["project"]
    wire, prod, life, memory, old = (ctx[k] for k in ("wire","prod","life","Memory","old"))
    baseline = life.counts(native.owner(),memory)
    start = native.frames + 1
    native.phase = "mish-%04d-create" % spec["index"]
    raw = bytes.fromhex(spec["root_hex"])
    root = prod.create(wire,native,0,spec["root_shape"],raw,spec["requires_grad"])
    root_meta = prod.meta(wire,native,root)
    view = root if spec["direct_leaf"] else native.run([old.view_packet(
        wire,root,spec["shape"],spec["input_strides"],spec["input_offset"])])[0]["value"]
    view_meta = strict.check_tensor(ctx,native,view,expected["input"])
    if spec["requires_grad"]:
        project.need(native.run([(93,view)])[0]["value"] == 1, "retain actual input-view gradient")
    native.phase = "mish-%04d-forward" % spec["index"]
    output = native.run([(3,65553,view)])[0]["value"]
    actual = dict(index=spec["index"], direct_leaf=bool(spec["direct_leaf"]), output=check_result(state,native,output,expected["output"],
                  "forward",counters,(root_meta,view_meta)))
    project.need(actual["output"]["graph_operation"] == (74 if spec["requires_grad"] else 0),
                 "actual declared Mish graph operation and no-grad boundary")
    if spec["requires_grad"]:
        parents = actual["output"]["graph_parents"]
        project.need(parents[0] != 0 and parents[1] == 0,
                     "one real owned native Mish gradient edge retains the saved input")
    releases = [output,root] if spec["direct_leaf"] else [output,view,root]
    if spec["requires_grad"]:
        seed_raw = bytes.fromhex(spec["seed_root_hex"])
        seed_root = prod.create(wire,native,0,(len(seed_raw)//4,),seed_raw,0)
        seed = native.run([old.view_packet(wire,seed_root,spec["shape"],spec["seed_strides"],0)])[0]["value"]
        strict.check_tensor(ctx,native,seed,expected["seed"])
        native.phase = "mish-%04d-backward" % spec["index"]
        project.need(native.run([(29,output,seed)])[0]["value"] == 1, "actual Mish seeded first backward")
        gradient = native.run([(11,root)])[0]
        project.need(gradient["value"] == len(raw)//4, "complete root gradient including all storage gaps")
        compare(gradient["payload"],bytes.fromhex(expected["root_gradient"]["logical_hex"]),
                "root-gradient",counters)
        retained = native.run([(91,view)])[0]["value"]
        actual.update(root_gradient_hex=gradient["payload"].hex(),
            retained_gradient=check_result(state,native,retained,expected["retained_gradient"],
                                           "retained-gradient",counters))
        compare(bytes.fromhex(actual["retained_gradient"]["logical_hex"]),
                bytes.fromhex(expected["contribution"]["logical_hex"]),
                "first-contribution-values",counters)
        releases = [retained,seed,seed_root] + releases
    strict.check_tensor(ctx,native,view,expected["input"])
    project.need(prod.meta(wire,native,root) == root_meta
                 and prod.physical(native,memory,root,root_meta)[0] == raw,
                 "complete source root bytes and metadata remain unchanged")
    native.phase = "mish-%04d-release" % spec["index"]
    strict.release(native,*releases)
    terminal = life.counts(native.owner(),memory)
    life.assert_results(baseline,terminal,0)
    actual.update(first_frame=start,last_frame=native.frames,terminal_counts=terminal)
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output","oracle-lock"):
        parser.add_argument("--"+name,type=lambda value:Path(value).resolve(),required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256","expected-qualifier-sha256"):
        parser.add_argument("--"+name,required=True)
    args = parser.parse_args()
    state = None
    native = None
    completed = []
    processes = []
    try:
        state = admit(args)
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        strict.progress(args.output,"waiting-oracle-lock")
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            strict.progress(args.output,"actual-strict-oracle-start")
            torch = strict.start_oracle(state,args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx["wire"])
            counters = dict(words=0,finite=0,NaN_classification=0,infinity=0,zero_sign=0,
                            max_absolute_error=0.0,max_relative_error=0.0)
            expected_dir = args.output/"expected"
            expected_dir.mkdir()
            with (args.output/"actual-cases.jsonl").open("x") as actual_file:
                for position,spec in enumerate(state["cases"]):
                    if position % BATCH == 0:
                        native = Capture(args.build/"heptatorch",
                            args.output/("native-%03d"%(position//BATCH)),owners)
                        ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
                    strict.dump(args.output/"current-case.json",spec)
                    expected = observe(torch,strict,spec)
                    strict.dump(expected_dir/("case-%04d.json"%position),expected)
                    actual = execute(state,native,spec,expected,counters)
                    actual_file.write(json.dumps(actual,sort_keys=True,allow_nan=False)+"\n")
                    actual_file.flush()
                    completed.append(position)
                    if (position+1)%BATCH == 0 or position+1 == len(state["cases"]):
                        first = position-position%BATCH
                        strict.finish_session(native,ctx,args.output,processes,"mish-main",
                                              first,position-first+1)
                        native = None
                        gc.collect()
                        strict.progress(args.output,"actual-matrix-progress",completed=len(completed),total=2632)
            state["project"].need(completed == list(range(2632)), "all2632 original input rows completed")
            controls = state["controls"]
            controls.configure(state, counters)
            native = Capture(args.build/"heptatorch", args.output/"lifecycle-native", owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            lifecycle_results = controls.lifecycle(torch, native, ctx, args.output)
            strict.finish_session(native,ctx,args.output,processes,"mish-lifecycle",0,26)
            native = None
            native = Capture(args.build/"heptatorch", args.output/"resource-native", owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            resource_result = controls.forward_resource(torch, native, ctx, args.output)
            strict.finish_session(native,ctx,args.output,processes,"mish-resource",0,1)
            native = None
            custody = strict.finish_oracle(state,args.output)
            report = dict(schema="heptatorch.integrated1154-prelu-handle-mish-cpu-f32.strict-main-matrix.v1",
                status="PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE",source_sha256=SOURCE,native_sha256=IMAGE,
                functions=1154,cases=2632,first_backwards=1320,native_processes=len(processes),
                finite_relative_tolerance=2e-6,finite_absolute_tolerance=2e-7,
                numerical_checks=counters,original_input_geometry_rows=1440,
                direct_special_and_finite_rows=1184,overlap_cancellation_rows=8,
                frozen_input_matrix_unchanged=True,direct_leaf_cases=1184,reference_custody=custody,
                two_cold_builds_checked=True,all_inputs_unchanged=True,
                source_input_manifest_sha256=state["project"].sha((args.output/"source-input-manifest.json").read_bytes()),
                owner_files=owners.records,native_executed=True,Torch_executed=True,
                native_processes_sha256=state["project"].sha((args.output/"native-processes.json").read_bytes()),
                NaN_payload_bitwise_identity_claimed=False,zero_classification_and_sign_exact=True,native_contribution_metadata_directly_observed=False,
                independent_physical_readback_completed=False,additional_lifecycle_and_resource_gates_completed=True,
                lifecycle_cases=len(lifecycle_results),actual_forward_allocation_refusal=resource_result,
                full_bounded_mish_qualification_complete=False,full_pytorch_rewrite_complete=False)
            strict.dump(args.output/"report.json",report)
            print(json.dumps({key:report[key] for key in ("status","source_sha256","native_sha256",
                "cases","first_backwards")}),flush=True)
    except BaseException:
        original_traceback = traceback.format_exc()
        cleanup = {}
        if native is not None:
            try:
                native.finish()
                cleanup["native_finish"] = "COMPLETE_NORMAL_EXIT_AND_EOF"
            except BaseException:
                cleanup["native_finish_error"] = traceback.format_exc()
        if state is not None and "wheel" in state:
            try:
                cleanup["strict_reference_finalization"] = state["strict"].finish_oracle(state,args.output)
            except BaseException:
                cleanup["strict_reference_finalization_error"] = traceback.format_exc()
        if args.output.is_dir():
            (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL",
                traceback=original_traceback,completed_cases=len(completed),cleanup=cleanup,
                partial_run_qualified=False),sort_keys=True,indent=2)+"\n")
        raise


if __name__ == "__main__":
    main()
