#!/usr/bin/env python3
"""Strict mixed activation graphs, with all original 180 exact compositions retained."""
import argparse
import fcntl
import gc
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105"
IMAGE = "f466f87ecf57820ea63a4573bfe0eb1a97b70e69454d79cdff88ac8501cc0e56"
CASES = "b6559b49ea46027a083604a598183a8395633e2ae20a2278d05584783197b6b4"
PROJECT = "a377d2eaf48f0955835f3e0af5d1dda5f59f2d6c3d659c791285a515450d4e69"
HELPER = "9575403eca19d13f0459731ffb9200da9ec8ec6c5291b9a33f80746f648ac26a"
ORIGINAL = "tools/current_runtime/canonical1009_activations/qualify_composition.py"
ORIGINAL_SHA256 = "07d641acf697b2210969d37ad4000fadb9ed7793b1a3f0b708ed5ea1064d7fea"
BATCH = 16
SELECTORS = dict(hardsigmoid=65543, hardswish=65544, elu=65545, hardshrink=65546,
                 softshrink=65547, leaky_relu=65541, silu=65548, softplus=65549, logsigmoid=65550)
GRAPHS = dict(hardsigmoid=64, hardswish=65, elu=66, hardshrink=67,
              softshrink=68, leaky_relu=62, silu=69, softplus=70, logsigmoid=71)


def load(path, name, expected=None):
    import hashlib
    import importlib.util
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete composition source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def parameters(name):
    if name in ("elu", "hardshrink", "softshrink"):
        return (0.5,)
    if name == "leaky_relu":
        return (0.125,)
    if name == "softplus":
        return (1.25, 20.0)
    return ()


def command(name, handle):
    return (3, SELECTORS[name], handle, *(
        struct.unpack("<Q", struct.pack("<d", value))[0] for value in parameters(name)))


def apply_reference(torch, name, value):
    function = getattr(torch.nn.functional, name)
    if name == "elu":
        return function(value, alpha=0.5)
    if name in ("hardshrink", "softshrink"):
        return function(value, lambd=0.5)
    if name == "leaky_relu":
        return function(value, negative_slope=0.125)
    if name == "softplus":
        return function(value, beta=1.25, threshold=20.0)
    return function(value)


def admit(args):
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
            and Path.cwd().resolve() == ROOT and "torch" not in sys.modules):
        raise ValueError("isolated fresh composition worker")
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / "NO_BYTECODE_CACHE"
    sys.pycache_prefix = str(cache)
    project = load(HERE / "project.py", "composition1036_project", PROJECT)
    helper = load(HERE.parent / "softplus_cpu_f32/qualify_main.py", "composition_original_numeric_helpers", HELPER)
    strict = helper.load(HERE.parent / "parameterized_elu_layout_f32/qualify.py", "composition_strict", helper.STRICT)
    q = helper.load(HERE.parent / "empty_saved_view_lifetime/qualify.py", "composition_capture", helper.HELPERS)
    custody = helper.load(ROOT / "tests/pinned_reference_custody.py", "composition_custody", helper.CUSTODY)
    profile_module = helper.load(HERE.parent / "successor_admission/profile.py", "composition_pair", helper.PROFILE)
    matrix = load(HERE / "composition_cases.py", "composition_fixed804_cases", CASES)
    original = load(ROOT / ORIGINAL, "composition_original180_inputs", ORIGINAL_SHA256)
    ctx = q.helpers()
    rows = matrix.cases()
    project.need(matrix.ORIGINAL_CHAINS == original.CHAINS and matrix.GEOMETRIES == original.GEOMETRIES,
                 "complete unchanged original chains and geometries")
    project.need(len(rows) == 804 and sum(row["original_exact_case"] for row in rows) == 180,
                 "all450 previous inputs plus354 LogSigmoid compositions; original180 exact predicates retained")
    (args.output / "source-inputs").mkdir()
    sources = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = strict.read(path, expected)
        digest = project.sha(raw)
        row = dict(bytes=len(raw), sha256=digest, snapshot="source-inputs/" + digest + ".bin",
                   mode=path.stat().st_mode & 0o777)
        project.need(str(path) not in sources or sources[str(path)] == row, "one actual source identity")
        snapshot = args.output / row["snapshot"]
        if snapshot.exists():
            project.need(snapshot.read_bytes() == raw, "complete repeated source snapshot")
        else:
            snapshot.write_bytes(raw)
            snapshot.chmod(0o400)
        sources[str(path)] = row
        return raw
    for path, raw in project.verify_inputs().items():
        project.need(bind(path, project.sha(raw)) == raw, "whole source closure")
    profile, physical = profile_module.admit_pair(args.build, args.second_build, project.verify_source,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=bind)
    project.need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE and profile["functions"] == 1036
                 and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"],
                 "actual complete1036 cold pair and original800 ancestry")
    for path, raw in q.witness.source_inventory(
            [project, helper, strict, q, custody, profile_module, matrix, original, *ctx["modules"],
             *list(sys.modules.values())]).items():
        project.need(bind(path, project.sha(raw)) == raw, "all executed source helpers")
    bind(Path(__file__).resolve(), args.expected_qualifier_sha256)
    derivation = load(HERE / "derive_composition.py", "composition1036_complete_derivation", '1a2810c94c651a4ca4fa8b2badea72a5f709ebf15e6ba872c6ea0622ea0b7b36')
    derivation.verify_generated(Path(__file__).resolve(), IMAGE)
    bind(HERE / "derive_composition.py", '1a2810c94c651a4ca4fa8b2badea72a5f709ebf15e6ba872c6ea0622ea0b7b36')
    bind(HERE.parent / "integrated_activation_f32/qualify_composition.py", '0e204b89d09bbf3f6f3b2a3355dd15107a998f10026d02f26f06a37800a1c4c7')
    bind(HERE.parent / "integrated_activation_f32/composition_cases.py", matrix.PARENT_SHA256)
    bind(ROOT / "tests/pytorch_oracle.py", strict.ORACLE)
    bind(ROOT / "compatibility/pytorch-oracle-lock.json", strict.LOCK)
    for name, value in (("profile.json", profile), ("two-cold-admission.json", physical),
                        ("source-input-manifest.json", sources), ("cases-input.json", rows)):
        strict.dump(args.output / name, value)
    return dict(project=project, helper=helper, strict=strict, q=q, custody=custody, ctx=ctx,
                profile=profile, physical=physical, cases=rows, sources=sources, cache=cache)


def observe(torch, strict, spec):
    root = strict.tensor(torch, bytes.fromhex(spec["root_hex"])).requires_grad_()
    view = torch.as_strided(root, spec["shape"], spec["input_strides"], spec["input_offset"])
    view.retain_grad()
    result = dict(index=spec["index"], input=strict.snapshot(view), stages=[])
    value = view
    for name in spec["chain"]:
        value = apply_reference(torch, name, value)
        result["stages"].append(dict(operation=name, tensor=strict.snapshot(value)))
    n = math.prod(spec["shape"])
    seed = torch.tensor([(-1.0 if index % 2 else 0.5) for index in range(n)],
                        dtype=torch.float32).reshape(spec["shape"])
    value.backward(seed)
    result.update(seed=strict.snapshot(seed), root_gradient=strict.snapshot(root.grad),
                  retained_gradient=strict.snapshot(view.grad))
    if strict.logical_raw(root).hex() != spec["root_hex"] or root._version != 0 or view._version != 0:
        raise AssertionError("composition reference preserves input storage and shared version")
    return result


def checked(state, native, handle, expected, label, counters, exact, previous=()):
    actual = state["helper"].check_result(state, native, handle, expected, label, counters, previous)
    if exact:
        state["project"].need(actual["physical_hex"] == expected["physical_hex"]
                              and actual["logical_hex"] == expected["logical_hex"],
                              "original180 exact output/gradient words: " + label)
    return actual


def execute(state, native, spec, expected, counters):
    ctx, strict, project = state["ctx"], state["strict"], state["project"]
    wire, prod, life, memory, old = (ctx[name] for name in ("wire", "prod", "life", "Memory", "old"))
    baseline = life.counts(native.owner(), memory)
    first = native.frames + 1
    native.phase = "composition-%04d" % spec["index"]
    raw = bytes.fromhex(spec["root_hex"])
    root = prod.create(wire, native, 0, (spec["span"],), raw, 1)
    root_meta = prod.meta(wire, native, root)
    view = native.run([old.view_packet(wire, root, spec["shape"], spec["input_strides"], spec["input_offset"])])[0]["value"]
    strict.check_tensor(ctx, native, view, expected["input"])
    project.need(native.run([(93, view)])[0]["value"] == 1, "retain input view")
    value = view
    outputs, stages = [], []
    for index, name in enumerate(spec["chain"]):
        previous = prod.meta(wire, native, value)
        value = native.run([command(name, value)])[0]["value"]
        outputs.append(value)
        actual = checked(state, native, value, expected["stages"][index]["tensor"],
                         name, counters, spec["original_exact_case"], (previous,))
        project.need(actual["graph_operation"] == GRAPHS[name], "actual mixed graph operation")
        stages.append(dict(operation=name, **actual))
    seed = prod.create(wire, native, 0, spec["shape"], bytes.fromhex(expected["seed"]["logical_hex"]), 0)
    project.need(native.run([(29, value, seed)])[0]["value"] == 1, "mixed graph first backward")
    gradient = native.run([(11, root)])[0]
    wanted = bytes.fromhex(expected["root_gradient"]["logical_hex"])
    project.need(gradient["value"] == spec["span"], "whole root gradient including storage gaps")
    if spec["original_exact_case"]:
        project.need(gradient["payload"] == wanted, "original180 exact root gradients")
    state["helper"].compare(gradient["payload"], wanted, "composed-root-gradient", counters)
    retained = native.run([(91, view)])[0]["value"]
    retained_result = checked(state, native, retained, expected["retained_gradient"],
                              "composed-retained-gradient", counters, spec["original_exact_case"])
    strict.check_tensor(ctx, native, view, expected["input"])
    project.need(prod.meta(wire, native, root) == root_meta
                 and prod.physical(native, memory, root, root_meta)[0] == raw,
                 "all composed operations preserve original source bytes/version")
    strict.release(native, retained, seed, *reversed(outputs), view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    return dict(index=spec["index"], stages=stages, root_gradient_hex=gradient["payload"].hex(),
                retained_gradient=retained_result, first_frame=first, last_frame=native.frames,
                terminal_counts=terminal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256", "expected-qualifier-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    state = native = None
    completed, processes = [], []
    try:
        state = admit(args)
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx["wire"])
            counters = dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                            max_absolute_error=0.0, max_relative_error=0.0)
            (args.output / "expected").mkdir()
            with (args.output / "actual-cases.jsonl").open("x") as actual_file:
                for position, spec in enumerate(state["cases"]):
                    if position % BATCH == 0:
                        native = Capture(args.build / "heptatorch", args.output / ("native-%03d" % (position // BATCH)), owners)
                        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
                    strict.dump(args.output / "current-case.json", spec)
                    expected = observe(torch, strict, spec)
                    strict.dump(args.output / "expected" / ("case-%04d.json" % position), expected)
                    actual = execute(state, native, spec, expected, counters)
                    actual_file.write(json.dumps(actual, sort_keys=True, allow_nan=False) + "\n")
                    actual_file.flush()
                    completed.append(position)
                    if (position + 1) % BATCH == 0 or position + 1 == len(state["cases"]):
                        first = position - position % BATCH
                        strict.finish_session(native, ctx, args.output, processes, "mixed-composition", first,
                                              position - first + 1)
                        native = None
                        gc.collect()
                        strict.progress(args.output, "actual-composition-progress", completed=len(completed), total=804)
            state["project"].need(completed == list(range(804)), "every frozen mixed composition completed")
            custody = strict.finish_oracle(state, args.output)
            report = dict(schema="heptatorch.integrated-logsigmoid-f32.composition.strict-main-matrix.v1",
                status="PASS_STRICT_MAIN_MATRIX_ONLY", source_sha256=SOURCE,
                native_sha256=state["profile"]["native_sha256"], functions=1036, cases=804, first_backwards=804,
                original_exact_compositions=180, new_mixed_compositions=624, ordered_pairs=81, triple_chains=29, quadruple_chains=24, preserved_previous_cases=450, logsigmoid_cases=354,
                finite_relative_tolerance=2e-6, finite_absolute_tolerance=2e-7, numerical_checks=counters,
                native_processes=len(processes), reference_custody=custody, owner_files=owners.records,
                two_cold_builds_checked=True, all_inputs_unchanged=True, native_executed=True, Torch_executed=True,
                source_input_manifest_sha256=state["project"].sha((args.output / "source-input-manifest.json").read_bytes()),
                independent_physical_readback_completed=False, full_pytorch_rewrite_complete=False)
            strict.dump(args.output / "report.json", report)
            print(json.dumps({key: report[key] for key in ("status", "cases", "first_backwards",
                                                          "source_sha256", "native_sha256")}), flush=True)
    except BaseException:
        failure = dict(status="FAIL", traceback=traceback.format_exc(), completed_cases=len(completed),
                       partial_run_qualified=False)
        if native is not None:
            try:
                native.finish()
            except BaseException:
                failure["native_cleanup"] = traceback.format_exc()
        if state is not None and "wheel" in state:
            try:
                failure["strict_reference_finalization"] = state["strict"].finish_oracle(state, args.output)
            except BaseException:
                failure["strict_reference_finalization_failure"] = traceback.format_exc()
        if args.output.is_dir():
            (args.output / "failure.json").write_text(json.dumps(failure, sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
