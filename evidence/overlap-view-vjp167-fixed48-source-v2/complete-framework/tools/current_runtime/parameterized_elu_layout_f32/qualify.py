#!/usr/bin/env python3
"""Actual ELU oracle/native qualification with bounded, fully captured sessions.

Recovered after execution-host loss. Expected values are observed from the
independently pinned Torch installation in this process. Prior captures and
prior qualification claims are not reused.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import resource
import runpy
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BATCH = 32
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
REFERENCE = "4a2a7393f7e0e4e56eb375aecd852316013997c1b2db7e33c93db43008efffc8"
ORIGINAL_GATE = "76ccc7a3124bb0cafc101c18ee61f178cd2f90c917de49a417c4ddde27a6cd20"
PILOT = "f9cb2f30e69e631cb0a74a4c0c655ae7981d3dc5130a107bc486197b3c4052c7"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORACLE = "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
LOCK = "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
ELU = 65545


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def read(path, expected=None):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "regular input: " + str(path))
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "input identity: " + str(path))
    return raw


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    path = Path(path).resolve()
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def progress(output, stage, **extra):
    status = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith(("VmRSS:", "VmHWM:", "VmSize:")):
            key, value = line.split(":", 1)
            status[key] = value.strip()
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith(("MemAvailable:", "Shmem:")):
            key, value = line.split(":", 1)
            status[key] = value.strip()
    row = dict(stage=stage, pid=os.getpid(), memory=status, **extra)
    with (output / "process-progress.jsonl").open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)


def tensor(torch, raw):
    return (torch.frombuffer(bytearray(raw), dtype=torch.float32).clone()
            if raw else torch.empty((0,), dtype=torch.float32))


def logical_raw(value):
    return bytes(value.detach().contiguous().clone().untyped_storage())


def snapshot(value):
    return dict(shape=list(value.shape), strides=list(value.stride()),
                numel=value.numel(), storage_offset=value.storage_offset() * 4,
                storage_bytes=value.untyped_storage().nbytes(), version=value._version,
                requires_grad=int(value.requires_grad),
                physical_hex=bytes(value.untyped_storage()).hex(),
                logical_hex=logical_raw(value).hex())


def observe(torch, spec):
    root = tensor(torch, bytes.fromhex(spec["root_hex"])).requires_grad_()
    view = torch.as_strided(root, spec["shape"], spec["input_strides"], spec["input_offset"])
    seed_root = tensor(torch, bytes.fromhex(spec["seed_root_hex"]))
    seed = torch.as_strided(seed_root, spec["shape"], spec["seed_strides"], 0)
    alpha = struct.unpack("<d", struct.pack("<Q", spec["alpha_u64"]))[0]
    output = torch.nn.functional.elu(view, alpha=alpha, inplace=False)
    contribution, = torch.autograd.grad(output, view, seed, retain_graph=True)
    view.retain_grad()
    output.backward(seed, retain_graph=True)
    need(logical_raw(root).hex() == spec["root_hex"] and root._version == view._version == 0,
         "actual Torch leaves source bytes and shared version unchanged")
    return dict(index=spec["index"], input=snapshot(view), seed=snapshot(seed),
                output=snapshot(output), contribution=snapshot(contribution),
                root_gradient=snapshot(root.grad), retained_gradient=snapshot(view.grad))


def check_tensor(ctx, native, handle, expected, fresh_from=()):
    meta = ctx["prod"].meta(ctx["wire"], native, handle)
    rank = len(expected["shape"])
    need(meta["rank"] == rank and meta["numel"] == expected["numel"]
         and meta["shape"][:rank] == expected["shape"]
         and meta["strides"][:rank] == expected["strides"]
         and all(meta[key] == expected[key] for key in
                 ("storage_offset", "storage_bytes", "version", "requires_grad")),
         "complete Tensor geometry, offset, storage, version and gradient metadata")
    physical, node = ctx["prod"].physical(native, ctx["Memory"], handle, meta)
    need(node[72] == 0 and physical.hex() == expected["physical_hex"],
         "complete physical F32 Storage equals the actual oracle")
    logical = native.run([(98, handle, 0, expected["numel"])])[0]
    need(logical["value"] == expected["numel"]
         and logical["payload"].hex() == expected["logical_hex"],
         "complete logical F32 words equal the actual oracle")
    for other in fresh_from:
        need(meta["storage_id"] != other["storage_id"] and meta["version_id"] != other["version_id"],
             "fresh output owns independent Storage and Version")
    return meta


def release(native, *handles):
    records = native.run([(41, handle) for handle in handles])
    need(all(row["value"] == 1 for row in records), "every public handle release succeeds")


def run_focused(spec, expected, native, ctx, output):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    first = native.frames + 1
    baseline = life.counts(native.owner(), memory)
    native.phase = "focused-%04d-create" % spec["index"]
    root_raw = bytes.fromhex(spec["root_hex"])
    root = prod.create(wire, native, 0, (len(root_raw) // 4,), root_raw, 1)
    root_meta = prod.meta(wire, native, root)
    view = native.run([old.view_packet(wire, root, spec["shape"],
                       spec["input_strides"], spec["input_offset"])])[0]["value"]
    input_meta = check_tensor(ctx, native, view, expected["input"])
    need(native.run([(93, view)])[0]["value"] == 1, "retain actual input-view gradient")
    target = native.run([(3, ELU, view, spec["alpha_u64"])])[0]["value"]
    output_meta = check_tensor(ctx, native, target, expected["output"], (root_meta, input_meta))
    seed_raw = bytes.fromhex(spec["seed_root_hex"])
    seed_root = prod.create(wire, native, 0, (len(seed_raw) // 4,), seed_raw, 0)
    seed = native.run([old.view_packet(wire, seed_root, spec["shape"], spec["seed_strides"], 0)])[0]["value"]
    check_tensor(ctx, native, seed, expected["seed"])
    native.phase = "focused-%04d-backward" % spec["index"]
    need(native.run([(29, target, seed)])[0]["value"] == 1, "actual ELU backward succeeds")
    gradient = native.run([(11, root)])[0]
    need(gradient["value"] == len(root_raw) // 4
         and gradient["payload"].hex() == expected["root_gradient"]["logical_hex"],
         "complete root gradient including every overlapping reduction and storage hole")
    retained = native.run([(91, view)])[0]["value"]
    retained_meta = check_tensor(ctx, native, retained, expected["retained_gradient"])
    need(prod.meta(wire, native, root) == root_meta
         and prod.physical(native, memory, root, root_meta)[0] == root_raw
         and prod.meta(wire, native, view) == input_meta,
         "ELU backward preserves source Storage and shared Version")
    native.phase = "focused-%04d-release" % spec["index"]
    release(native, retained, target, seed, seed_root, view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    return dict(index=spec["index"], first_frame=first, last_frame=native.frames,
                output_meta=output_meta, retained_meta=retained_meta, terminal_counts=terminal)


def finish_session(native, ctx, output, processes, family, first_case, cases):
    native.phase = "terminal-owner-audit"
    need(native.run([(53,)])[0]["value"] == 1, "actual terminal owner audit")
    native.finish()
    directory = native.directory
    receipt = json.loads(read(directory / "native-terminal.json"))
    row = dict(path=str(directory.relative_to(output)), family=family, first_case=first_case,
               cases=cases, pid=native.pid, frames=native.frames, exit_code=native.exit_code,
               stdout_EOF=receipt["stdout_EOF_observed_by_frozen_finish"],
               stderr_EOF=receipt["stderr_EOF_observed_by_frozen_finish"])
    for name, filename in (("requests", "requests.frames.bin"), ("responses", "responses.frames.bin"),
                           ("owner_events", "owner-events.jsonl"), ("transport", "transport.json"),
                           ("terminal", "native-terminal.json")):
        row[name + "_sha256"] = sha(read(directory / filename))
    processes.append(row)
    dump(output / "native-processes.json", processes)
    native.events.clear()
    native.rows.clear()
    gc.collect()
    return row


def lifecycle(torch, native, ctx, output):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    results = []
    geometries = (
        ("overlap", (33, 3), (0, 1), (1, 33), 3),
        ("dense-singleton", (2, 1, 3), (1, 100, 2), (1, 100, 2), 6),
        ("empty", (2, 0), (1, 2), (1, 2), 4),
    )
    for label, shape, input_strides, seed_strides, extent in geometries:
        for mode in ("repeat", "release-root-first", "saved-version"):
            native.phase = "lifecycle-" + label + "-" + mode
            first = native.frames + 1
            baseline = life.counts(native.owner(), memory)
            source = struct.pack("<f", 0.5) * extent
            seed_extent = 4 if math.prod(shape) == 0 else 1 + sum((n - 1) * s for n, s in zip(shape, seed_strides))
            seed_raw = struct.pack("<f", 2.0) * seed_extent
            tr = tensor(torch, source).requires_grad_()
            tv = torch.as_strided(tr, shape, input_strides, 0)
            tv.retain_grad()
            tsr = tensor(torch, seed_raw)
            ts = torch.as_strided(tsr, shape, seed_strides, 0)
            ty = torch.nn.functional.elu(tv, alpha=0.5, inplace=False)
            root = prod.create(wire, native, 0, (extent,), source, 1)
            view = native.run([old.view_packet(wire, root, shape, input_strides, 0)])[0]["value"]
            need(native.run([(93, view)])[0]["value"] == 1, "lifecycle retain_grad")
            target = native.run([(3, ELU, view, 0x3fe0000000000000)])[0]["value"]
            seed_root = prod.create(wire, native, 0, (seed_extent,), seed_raw, 0)
            seed = native.run([old.view_packet(wire, seed_root, shape, seed_strides, 0)])[0]["value"]
            rounds = []
            root_live = True
            if mode == "release-root-first":
                release(native, root)
                root_live = False
                native.error([(13, root)], 1)
            if mode == "saved-version":
                need(native.run([(95, root, 0x3f800000)])[0]["value"] == root,
                     "public in-place source mutation")
                with torch.no_grad():
                    tr.add_(1)
                refused = False
                try:
                    ty.backward(ts, retain_graph=True)
                except RuntimeError:
                    refused = True
                need(refused, "actual Torch saved-version refusal")
                native.error([(29, target, seed)], 6)
                need(prod.meta(wire, native, root)["version"] == 1,
                     "shared source Version increments exactly once")
            else:
                for number in range(2 if mode == "repeat" else 1):
                    ty.backward(ts, retain_graph=True)
                    need(native.run([(29, target, seed)])[0]["value"] == 1,
                         "lifecycle actual backward")
                    root_hex = logical_raw(tr.grad).hex()
                    if root_live:
                        row = native.run([(11, root)])[0]
                        need(row["value"] == extent and row["payload"].hex() == root_hex,
                             "exact accumulated root gradient")
                    retained = native.run([(91, view)])[0]["value"]
                    expected = snapshot(tv.grad)
                    check_tensor(ctx, native, retained, expected)
                    release(native, retained)
                    rounds.append(dict(round=number + 1, root_gradient_hex=root_hex,
                                       retained_gradient=expected))
            release(native, target, seed, seed_root, view)
            if root_live:
                release(native, root)
            native.error([(3, ELU, view, 0x3fe0000000000000)], 1)
            terminal = life.counts(native.owner(), memory)
            life.assert_results(baseline, terminal, 0)
            results.append(dict(name=label, mode=mode, rounds=rounds,
                                first_frame=first, last_frame=native.frames,
                                terminal_counts=terminal))
    for dtype, width in ((1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
        native.phase = "lifecycle-dtype-%d" % dtype
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        handle = prod.create(wire, native, dtype, (2,), bytes(2 * width), 0)
        native.error([(3, ELU, handle, 0x3fe0000000000000)], 7)
        release(native, handle)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(dtype=dtype, expected_status=7, first_frame=first,
                            last_frame=native.frames, terminal_counts=terminal))
    need(len(results) == 14, "all nine lifecycle and five dtype cases")
    dump(output / "lifecycle.json", results)
    return results


def vm_size(pid):
    for line in Path("/proc/%d/status" % pid).read_text().splitlines():
        if line.startswith("VmSize:"):
            fields = line.split()
            need(fields[2] == "kB", "Linux VmSize unit")
            return int(fields[1]) * 1024
    raise AssertionError("actual native VmSize is present")


def forward_resource(torch, native, ctx, output):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    baseline = life.counts(native.owner(), memory)
    native.phase = "forward-resource-create"
    shape, strides, extent = (64, 128), (256, 1), 16256
    source = struct.pack("<f", 0.5) * extent
    tr = tensor(torch, source).requires_grad_()
    tv = torch.as_strided(tr, shape, strides, 0)
    ty = torch.nn.functional.elu(tv, alpha=0.5, inplace=False)
    root = prod.create(wire, native, 0, (extent,), source, 1)
    view = native.run([old.view_packet(wire, root, shape, strides, 0)])[0]["value"]
    command = (3, ELU, view, 0x3fe0000000000000)
    packet = wire.packet([command])
    before_limits = Path("/proc/%d/limits" % native.pid).read_bytes()
    before_status = Path("/proc/%d/status" % native.pid).read_bytes()
    (output / "resource-limits-before.txt").write_bytes(before_limits)
    (output / "resource-status-before.txt").write_bytes(before_status)
    original_limit = resource.prlimit(native.pid, resource.RLIMIT_AS)
    restricted = vm_size(native.pid) + 65536
    held = []
    refusal = None
    try:
        resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original_limit[1]))
        (output / "resource-limits-restricted.txt").write_bytes(Path("/proc/%d/limits" % native.pid).read_bytes())
        native.phase = "forward-resource-pressure"
        for attempt in range(1, 129):
            before = native.owner()
            status, records = wire.parse(native.exchange(packet))
            if status:
                need(status == 3 and records == [] and native.owner() == before,
                     "real memory refusal returns status 3 and rolls back the entire owner")
                refusal = dict(attempt=attempt, frame=native.frames, status=status)
                break
            need(len(records) == 1 and records[0]["opcode"] == 3, "actual pressure allocation")
            held.append(records[0]["value"])
        need(refusal is not None, "bounded pressure reaches a real native allocation refusal")
    finally:
        resource.prlimit(native.pid, resource.RLIMIT_AS, original_limit)
    after_limits = Path("/proc/%d/limits" % native.pid).read_bytes()
    (output / "resource-limits-after.txt").write_bytes(after_limits)
    need(after_limits == before_limits, "native address-space limit restored exactly")
    native.phase = "forward-resource-recovery"
    target = native.run([command])[0]["value"]
    check_tensor(ctx, native, target, snapshot(ty))
    seed_raw = struct.pack("<f", 1.0) * math.prod(shape)
    ts = tensor(torch, seed_raw).reshape(shape)
    seed = prod.create(wire, native, 0, shape, seed_raw, 0)
    ty.backward(ts)
    need(native.run([(29, target, seed)])[0]["value"] == 1, "backward after allocation-refusal recovery")
    actual = native.run([(11, root)])[0]
    need(actual["value"] == extent and actual["payload"] == logical_raw(tr.grad),
         "exact complete root cotangent after resource recovery")
    native.phase = "forward-resource-release"
    release(native, *held, target, seed, view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    result = dict(**refusal, request_sha256=sha(packet), native_limit_bytes=restricted,
                  successful_pressure_allocations=len(held), recovery_forward_succeeded=True,
                  recovery_backward_succeeded=True, terminal_counts=terminal)
    dump(output / "resource.json", result)
    return result


def admit(args, output, source_admission=None):
    need(__debug__ and not sys.flags.optimize and sys.flags.dont_write_bytecode,
         "unoptimized bytecode-disabled qualification")
    need(sys.flags.isolated and Path.cwd().resolve() == REPOSITORY,
         "isolated actual oracle process in the exact source checkout")
    cache = output / "NO_BYTECODE_CACHE"
    need(not cache.exists(), "fresh cache-exclusion prefix")
    sys.pycache_prefix = str(cache)
    progress(output, "begin-source-admission")
    q = load(REPOSITORY / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
             "elu_layout_capture", HELPERS)
    ctx = q.helpers()
    project = load(HERE / "project.py", "elu_layout_project")
    common = load(REPOSITORY / "tools/current_runtime/unified_cpu/qualify.py",
                  "elu_layout_build_admission", COMMON)
    reference = load(REPOSITORY / "tools/current_runtime/parameterized_elu_f32/validation/probe_reference.py",
                     "elu_layout_original_reference", REFERENCE)
    gate = load(REPOSITORY / "tools/current_runtime/parameterized_elu_f32/validation/qualify_captured1536.py",
                "elu_layout_original_assertions", ORIGINAL_GATE)
    custody = load(REPOSITORY / "tests/pinned_reference_custody.py", "elu_layout_custody", CUSTODY)
    cases_module = load(HERE / "cases.py", "elu_layout_cases")
    derivation = gate.verify_case_body()
    dump(output / "original-case-body-preservation.json", derivation)
    sources = {}
    snapshots = output / "source-inputs"
    snapshots.mkdir()

    def bind_raw(path, raw):
        path = Path(path).resolve()
        digest = sha(raw)
        row = dict(bytes=len(raw), sha256=digest, snapshot="source-inputs/" + digest + ".bin")
        if str(path) in sources:
            need(sources[str(path)] == row, "source input stable during admission")
        destination = output / row["snapshot"]
        if not destination.exists():
            with destination.open("xb") as stream:
                stream.write(raw)
        else:
            need(sha(read(destination)) == digest, "source snapshot digest collision")
        sources[str(path)] = row

    watched = project.verify_inputs(REPOSITORY)
    for path, raw in watched.items():
        bind_raw(path, raw)
    watched.clear()
    del watched
    for path, raw in q.witness.source_inventory([q, common, reference, gate, project, cases_module,
                                                 *ctx["modules"], *list(sys.modules.values())]).items():
        bind_raw(path, raw)
    for path, expected in (
        (HERE / "qualify.py", None), (HERE / "cases.py", None),
        (REPOSITORY / "tests/pytorch_oracle.py", ORACLE),
        (REPOSITORY / "compatibility/pytorch-oracle-lock.json", LOCK),
        (REPOSITORY / "tests/pinned_reference_custody.py", CUSTODY),
        (REPOSITORY / "tools/current_runtime/parameterized_elu_f32/validation/pilot_captured.py", PILOT),
    ):
        bind_raw(path, read(path, expected))
    if source_admission is not None:
        callback_path = Path(source_admission.__code__.co_filename).resolve()
        bind_raw(callback_path, read(callback_path))
    script_path = Path(sys.argv[0]).resolve()
    bind_raw(script_path, read(script_path))
    original = read(args.original_source, project.PARENT)
    bind_raw(args.original_source, original)
    progress(output, "original-inputs-verified", source_inputs=len(sources))
    builds = []
    source = None
    for index, directory in enumerate([args.build] + ([args.second_build] if getattr(args, "second_build", None) else [])):
        built, entities = common.admit_build(REPOSITORY, directory)
        current = read(directory / "runtime.hepta", built["source_sha256"])
        for path, raw in entities.items():
            bind_raw(path, raw)
        entities.clear()
        del entities, raw
        if source is None:
            source = current
        else:
            need(current == source and built["native_sha256"] == builds[0]["native_sha256"]
                 and built["units"] == builds[0]["units"],
                 "two cold builds reproduce every source, object and executable byte")
            need(directory.resolve() != args.build.resolve(), "distinct cold build directories")
        builds.append(built)
        gc.collect()
        progress(output, "cold-build-admitted", build=index + 1, functions=built["functions"])
    if source_admission is None:
        proof = project.admit(original, source)
    else:
        proof = source_admission(original, source)
        need(isinstance(proof, dict), "explicit composed-source admission receipt")
        need(isinstance(proof.get("schema"), str) and bool(proof["schema"])
             and proof.get("source_sha256") == sha(source)
             and proof.get("functions") == builds[0]["functions"]
             and proof.get("whole_source_inverse_verified") is True
             and proof.get("numerical_qualification_transferred") is False,
             "composed callback binds the actual complete source, function census and inverse without numeric transfer")
        closure = proof.get("source_inputs")
        need(isinstance(closure, dict) and bool(closure),
             "composed callback supplies its explicit source dependency closure")
        for spelling, identity in closure.items():
            path = Path(spelling)
            need(path.is_absolute() and path.resolve() == path,
                 "normalized absolute callback dependency path")
            if isinstance(identity, bytes):
                need(read(path) == identity, "callback source bytes match the actual dependency")
                bind_raw(path, identity)
            else:
                expected_sha = identity if isinstance(identity, str) else identity.get("sha256")
                need(isinstance(expected_sha, str) and len(expected_sha) == 64,
                     "callback dependency has an explicit SHA-256")
                bind_raw(path, read(path, expected_sha))
        proof = dict(proof, source_inputs={str(Path(path)): sources[str(Path(path))]["sha256"] for path in closure})
        del closure, identity
        for path, raw in q.witness.source_inventory([*list(sys.modules.values())]).items():
            bind_raw(path, raw)
    dump(output / "source-admission.json", proof)
    dump(output / "source-input-manifest.json", sources)
    del original, source
    gc.collect()
    progress(output, "source-raw-released", source_inputs=len(sources))
    return dict(q=q, ctx=ctx, reference=reference, gate=gate, custody=custody,
                cases_module=cases_module, derivation=derivation, sources=sources,
                built=builds[0], two_cold_builds_checked=len(builds) == 2,
                source_admission=proof, cache=cache)


def start_oracle(state, output):
    custody = state["custody"]
    capsule = output / "reference-capsule"
    capsule.mkdir()
    capture = custody.begin_torch_capture(capsule)
    support = REPOSITORY / "tests/pytorch_oracle.py"
    previous = sys.argv
    try:
        sys.argv = [str(support), str(output / "NO_NATIVE_EXECUTABLE"),
                    str(output / "oracle-error.json"),
                    str(REPOSITORY / "compatibility/pytorch-oracle-lock.json")]
        original = runpy.run_path(str(support), run_name="heptatorch_elu_layout_actual_oracle")
    finally:
        sys.argv = previous
        custody.finish_torch_capture(capture)
    torch, provenance = original["torch"], original["PROVENANCE"]
    need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
         and all(value is True for value in provenance["checks"].values()),
         "all original eleven strict provenance predicates")
    need(torch.__version__ == "2.15.0+cpu" and torch.version.git_version ==
         "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1,
         "exact locked wheel, AVX2 backend and one CPU thread")
    dump(output / "oracle-provenance.json", provenance)
    receipt = custody.record_reference(REPOSITORY, capsule, torch, provenance, False)
    need(all(row["bytes"] == 0 for row in receipt["import_streams"].values()),
         "complete silent actual Torch import")
    progress(output, "eleven-original-provenance-checks-passed")
    progress(output, "before-installed-wheel-capture")
    wheel = custody.capture_wheel_entities(REPOSITORY, capsule, receipt["actual_process"])
    need(len(wheel["record"]["members"]) == 12567, "all original immutable installed wheel members")
    progress(output, "after-installed-wheel-capture", installed_members=12567)
    state.update(torch=torch, provenance=provenance, receipt=receipt, wheel=wheel, capsule=capsule)
    return torch


def finish_oracle(state, output):
    progress(output, "before-final-installed-wheel-capture")
    state["custody"].finish_wheel_entities(
        state["wheel"], state["custody"].actual_process(Path(sys.argv[0]).resolve()))
    progress(output, "after-final-installed-wheel-capture", installed_members=12567)
    for path, row in state["sources"].items():
        need(sha(read(path)) == row["sha256"], "source input unchanged after actual qualification: " + path)
    need(not state["cache"].exists(), "qualification imported no cached bytecode and wrote no bytecode")
    return dict(original_eleven_checks=state["provenance"]["checks"],
                installed_before_members=12567, installed_after_members=12567)


def evidence_manifest(directory):
    rows = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "evidence contains no symbolic links")
        if path.is_dir():
            continue
        need(path.is_file(), "evidence contains only regular files")
        before = path.stat()
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        after = path.stat()
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
             == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
             "evidence remains stable during complete manifest capture")
        rows[str(path.relative_to(directory))] = dict(bytes=after.st_size, sha256=digest)
    return rows


def write_row(stream, row):
    stream.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
    stream.flush()


def run(args, source_admission=None):
    args.output = args.output.absolute()
    args.build = args.build.absolute()
    args.original_source = args.original_source.absolute()
    if getattr(args, "second_build", None):
        args.second_build = args.second_build.absolute()
    need(getattr(args, "second_build", None) is not None,
         "complete numerical qualification requires two independent cold builds")
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    native = None
    owners = None
    focused_results, original_results, processes = [], [], []
    totals = dict(forwards=0, backwards=0, alpha_refusals=0)
    try:
        state = admit(args, output, source_admission)
        torch = start_oracle(state, output)
        q, ctx = state["q"], state["ctx"]
        wire = ctx["wire"]
        focused_cases = state["cases_module"].cases()
        original_cases = state["reference"].cases()
        need(len(focused_cases) == 720 and len(original_cases) == 1536, "complete declared input matrices")
        dump(output / "focused-cases.json", focused_cases)
        dump(output / "original-cases.json", original_cases)
        owners = q.Owners(output)
        Capture = q.capture_session_class(wire)
        with (output / "focused-reference.jsonl").open("x") as refs, (output / "focused-native.jsonl").open("x") as rows:
            for group, first in enumerate(range(0, len(focused_cases), BATCH)):
                native = Capture(args.build / "heptatorch", output / ("focused-native-%03d" % group), owners)
                ctx["count"].initialize(ctx["prod"], wire, native, ctx["Memory"], ctx["life"])
                end = min(first + BATCH, len(focused_cases))
                for index in range(first, end):
                    spec = focused_cases[index]
                    dump(output / "current-case.json", dict(family="focused", case=spec))
                    expected = observe(torch, spec)
                    write_row(refs, expected)
                    result = run_focused(spec, expected, native, ctx, output)
                    focused_results.append(result)
                    write_row(rows, result)
                finish_session(native, ctx, output, processes, "focused", first, end - first)
                native = None
                dump(output / "owners.json", owners.records)
                progress(output, "focused-completed", completed=len(focused_results), total=720)
        with (output / "original-reference.jsonl").open("x") as refs, (output / "original-native.jsonl").open("x") as rows:
            for group, first in enumerate(range(0, len(original_cases), BATCH)):
                native = Capture(args.build / "heptatorch", output / ("original-native-%03d" % group), owners)
                ctx["count"].initialize(ctx["prod"], wire, native, ctx["Memory"], ctx["life"])
                end = min(first + BATCH, len(original_cases))
                for index in range(first, end):
                    spec = original_cases[index]
                    expected = state["reference"].observe(torch, spec)
                    write_row(refs, expected)
                    native.phase = "original-%04d" % index
                    first_frame = native.frames + 1
                    result, counts = state["gate"].run_case(spec, expected, native, ctx, output)
                    result.update(first_frame=first_frame, last_frame=native.frames)
                    original_results.append(result)
                    write_row(rows, result)
                    for key in totals:
                        totals[key] += counts[key]
                finish_session(native, ctx, output, processes, "original1536", first, end - first)
                native = None
                dump(output / "owners.json", owners.records)
                progress(output, "original-completed", completed=len(original_results), total=1536)
        need(totals == dict(forwards=1440, backwards=1440, alpha_refusals=96),
             "all original1536 success and finite-alpha overflow branches")
        native = Capture(args.build / "heptatorch", output / "lifecycle-native", owners)
        ctx["count"].initialize(ctx["prod"], wire, native, ctx["Memory"], ctx["life"])
        life_rows = lifecycle(torch, native, ctx, output)
        finish_session(native, ctx, output, processes, "lifecycle", 0, len(life_rows))
        native = None
        progress(output, "lifecycle-completed", cases=len(life_rows))
        native = Capture(args.build / "heptatorch", output / "resource-native", owners)
        ctx["count"].initialize(ctx["prod"], wire, native, ctx["Memory"], ctx["life"])
        resource_row = forward_resource(torch, native, ctx, output)
        finish_session(native, ctx, output, processes, "resource", 0, 1)
        native = None
        dump(output / "owners.json", owners.records)
        progress(output, "forward-resource-completed", cases=1)
        custody_result = finish_oracle(state, output)
        need(len(processes) == 73 and len({row["pid"] for row in processes}) == 73,
             "all 73 independently executed native sessions")
        built = state["built"]
        result = dict(schema="heptatorch.parameterized-elu-layout-f32.qualification.v1",
                      status="PASS_ACTUAL_ELU_LAYOUT", source_sha256=built["source_sha256"],
                      native_sha256=built["native_sha256"], functions=built["functions"],
                      focused_cases=len(focused_results), original_cases=len(original_results),
                      original_totals=totals, lifecycle_cases=len(life_rows), resource_cases=1,
                      original_case_derivation=state["derivation"],
                      two_cold_builds_checked=state["two_cold_builds_checked"],
                      source_admission=state["source_admission"],
                      **custody_result, native_processes=len(processes),
                      maximum_cases_per_numerical_process=BATCH,
                      frames=sum(row["frames"] for row in processes),
                      native_exit_codes=[row["exit_code"] for row in processes],
                      owners=owners.records, source_inputs=state["sources"],
                      evidence_files=evidence_manifest(output),
                      oracle_provenance=state["provenance"],
                      actual_process=state["receipt"]["actual_process"],
                      native_execution_performed=True, Torch_execution_performed=True,
                      independent_physical_readback_completed=False,
                      lifecycle_resource_numerical_predicates_replayed=False,
                      full_pytorch_rewrite_complete=False)
        dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in
              ("status", "source_sha256", "native_sha256", "focused_cases", "original_cases",
               "lifecycle_cases", "resource_cases", "native_processes", "frames")}, sort_keys=True), flush=True)
        return result
    except BaseException as exc:
        dump(output / "failure.json", dict(status="FAIL", exception=repr(exc),
             traceback=traceback.format_exc(), focused_completed=len(focused_results),
             original_completed=len(original_results), original_totals=totals,
             native_processes_completed=len(processes), full_pytorch_rewrite_complete=False))
        if owners is not None:
            dump(output / "owners.json", owners.records)
        if native is not None and not native.finished:
            try:
                native.finish()
            except BaseException as cleanup:
                dump(output / "native-cleanup-failure.json", dict(exception=repr(cleanup)))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", required=True, type=Path)
    parser.add_argument("--second-build", required=True, type=Path)
    parser.add_argument("--original-source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
