"""Whole-file inverses for original Sum32; only image and producer wiring change."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding

base, image = binding.utility, binding.image


def region(raw, start, end):
    base.need(raw.count(start) == raw.count(end) == 1, "one complete preserved Sum32 source region")
    return raw[raw.index(start):raw.index(end)]


def derive(name):
    base.need(name in binding.ORIGINAL_PINS, "one full original Sum32 module")
    path = binding.ORIGINAL / name
    raw = base.read(path, binding.ORIGINAL_PINS[name])
    edits, allowed, preserved = [], set(), []
    if name == "source.py":
        edits = [
            (b"import admission\n", b"import admission\nimport binding\n", 1,
             "select the pinned complete existing grad_fn adapter without changing original packages"),
            (b'code stays unchanged")],\n        allowed_functions={"main"})',
             b'''code stays unchanged"),
        (b'            parent = load(parent_root / "vendor/replay_direct_view14.py", "current_sum32_original_case")',
         b'            parent = EXPLICIT_SUM32_GETTER.load_parent(parent_root, out, inputs)', 1,
         "execute the exact existing two-call explicit grad_fn adapter; all original SumCase predicates remain")],
        allowed_functions={"main"})''', 1,
             "extend only the native parent loader through the frozen full-support getter inverse"),
            (b"dict(INTEGRATED_HELPER=helper)",
             b"dict(INTEGRATED_HELPER=helper, EXPLICIT_SUM32_GETTER=binding.getter())", 1,
             "bind the entire original driver to the explicit two-query parent loader"),
            (b"source_or_numerical_predicates_modified=False, original_expected_values_modified=False,",
             b"source_or_numerical_predicates_modified=False, original_expected_values_modified=False,\n"
             b"        comparison_reader_transport_calls_modified=True, grad_fn_getter_mode=1,\n"
             b"        explicit_getter_calls=2, metadata_getter_mode=0,", 1,
             "retain the exact distinction between query transport and unchanged original predicates"),
            (b"inputs, 2322)", b"inputs, 2537)", 1,
             "the complete original Owner adapter receives the actual2537 function count"),
            (b"integrated2322", b"extensions2537", raw.count(b"integrated2322"),
             "record the selected exact2537 source/preparation subject"),
            (b"default2322", b"exact2537", 1,
             "name the explicitly selected complete2537 helper"),
        ]
        allowed = {"derive_worker", "original_gate", "setup", "prepare"}
    elif name in ("worker.py", "read.py"):
        edits = [
            (b"import ci_admission", b"import binding", 1,
             "select the explicit complete2537 admission before the whole original driver loads"),
            (b"ci_admission.install(args.admission_config)",
             b"binding.install(args.admission_config)", 1,
             "bind the whole retained image and Sum32 source derivatives"),
        ]
        allowed = {"main"}
        if name == "worker.py":
            edits.extend([
                (b"default-parent2322", b"exact2537", 1, "the actual selected image in the wrapper description"),
                (b"original_sum32_integrated2322_sources", b"original_sum32_extensions2537_sources", 1,
                 "unambiguous actual module subject"),
            ])
        else:
            edits.extend([
                (b"inputs, 2322)", b"inputs, 2537)", 1,
                 "reproduce the complete original Owner adapter for all2537 functions"),
                (b"owner.bind_profile(admission.SOURCE, admission.IMAGE, 2322)",
                 b"owner.bind_profile(admission.SOURCE, admission.IMAGE, 2537)", 1,
                 "the full original Owner predicates inspect the actual image"),
                (b"heptatorch.integrated2322.original-sum32.complete-owner-replay.v1",
                 b"heptatorch.extensions2537.original-sum32.complete-owner-replay.v4", 1,
                 "separate replay receipt for this image; original PASS predicate remains unchanged"),
                (b'        wire_path = shared / "parent-native32-source/vendor/protocol.py"',
                 b'        binding.getter().verify_parent(shared / "parent-native32-source", native, inputs)\n'
                 b'        wire_path = shared / "parent-native32-source/vendor/protocol.py"', 1,
                 "independently regenerate and bind the exact native two-query getter before replay"),
            ])
            preserved = [
                (b"    def census(directory):", b"    try:\n"),
                (b"        gate, unused_gate_bytes, gate_proof =", b"        prep_path ="),
                (b"        wire_path =", b'    report["inputs"] ='),
            ]
    else:
        edits = [
            (b"common2322", b"exact2537", raw.count(b"common2322"), "actual candidate in the full suite description"),
            (b"import ci_admission", b"import binding\nimage = binding.image", 1,
             "reuse the frozen full2537 image reader and complete original Sum32 derivations"),
            (b"heptatorch.integrated2322.original-sum32.full-suite.v1",
             b"heptatorch.extensions2537.original-sum32.full-suite.v4", 1,
             "separate full original32 qualification receipt"),
            (b"native_image_functions=2322", b"native_image_functions=2537", 1,
             "all2537 native functions"),
            (b'''        pins = {"source.py": SOURCE_READER, "worker.py": WORKER, "read.py": READER}
        for name in ("source.py", "worker.py", "read.py", "suite.py"):
            path = HERE / name
            raw = inputs.bind(path, pins.get(name))
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / name).write_bytes(raw)
        for name, pin in source.COMMON_PINS.items():
            path = source.COMMON / name
            raw = inputs.bind(path, pin)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / ("common-" + name)).write_bytes(raw)''',
             b'''        for index, path in enumerate(binding.source_paths()):
            raw = inputs.bind(path)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / ("%03d-" % index + path.name)).write_bytes(raw)
        executed = {}
        for name, raw in binding.planned().items():
            path = output / "derivations" / name
            path.write_bytes(raw)
            pin = admission.identity(inputs.bind(path))
            producers[str(path)] = pin
            executed[name] = dict(path=str(path), **pin)''', 1,
             "bind every whole predecessor/current producer and every executed complete derivation"),
            (b'rechecker = repository / "tools/current_runtime/triangle_integrated_v1/recheck.py"',
             b'rechecker = repository / "tests/rankn_extensions_legacy_v2/build_recheck.py"', 1,
             "the complete frozen eleven-stage2537 source/native/ancestry rechecker"),
            (b'            "--native-sha256", admission.IMAGE, "--output", before_path], 300)',
             b'            "--source-sha256", image.SOURCE, "--native-sha256", image.IMAGE, "--output", before_path], 300)', 1,
             "explicit source and ELF for the actual complete before-build check"),
            (b"ci_admission.validate_default(before, build_report, inputs.bind)",
             b"image.validate(before, build_report, inputs.bind)", 1,
             "all original paired2414 predicates and eleven later inverse stages"),
            (b'build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)',
             b'build = (build_report.parent / "native").resolve(strict=True)', 1,
             "the actual single2537 native build directory belonging to the outer build"),
            (b'config = dict(schema="heptatorch.integrated2322.original35-admission-config.v1",\n'
             b'            ci_admission=ci_admission.KIND, original_repository=str(original), build_directory=str(build),',
             b'config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,\n'
             b'            sum32_admission=binding.KIND, executed_derivations=executed,\n'
             b'            original_repository=str(original), build_directory=str(build),', 1,
             "explicit exact2537 Profile and all retained Sum32 source derivatives"),
            (b"paired_build_report=dict(", b"outer_build_report=dict(", 1,
             "this candidate is one cold build; full paired2414 ancestry remains separately admitted"),
            (b'            "--native-sha256", admission.IMAGE, "--output", after_path], 300)',
             b'            "--source-sha256", image.SOURCE, "--native-sha256", image.IMAGE, "--output", after_path], 300)', 1,
             "repeat the complete exact2537 source/ELF admission after native and pure replay"),
            (b"ci_admission.validate_default(after, build_report, inputs.bind)",
             b"image.validate(after, build_report, inputs.bind)", 1,
             "byte-identical full before/after proof and all products"),
            (b"PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_INTEGRATED2322",
             b"PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_EXTENSIONS2537", 2,
             "name the actual qualified image only after every original predicate succeeds"),
        ]
        allowed = {"main"}
        preserved = [
            (b"        def run(name, command, timeout):", b"        flags ="),
            (b'        run("native", flags +', b"        after_path ="),
        ]
    body, proof = base.edited(raw, edits, allowed_functions=allowed)
    unchanged = []
    for start, end in preserved:
        previous, current = region(raw, start, end), region(body, start, end)
        base.need(previous == current, "entire original Sum32 comparison/frame/Owner/process region unchanged")
        unchanged.append(dict(start=start.decode(), end=end.decode(), **base.identity(previous)))
    proof.update(schema="heptatorch.extensions2537.original-sum32.whole-file-inverse.v4",
                 original_file=str(path), cases=32, reference_events=626,
                 source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                 original_numerical_reference_owner_rollback_predicates_unchanged=True,
                 preserved_complete_regions=unchanged, native_executed=False, Torch_executed=False,
                 inherited_runtime_qualification_transferred=False,
                 complete_original_file_recovered=True)
    return body, proof


def files():
    rows = {}
    for name in binding.ORIGINAL_PINS:
        body, proof = derive(name)
        rows["sum32-" + name] = body
        rows["sum32-" + name.removesuffix(".py") + "-inverse.json"] = image.json_bytes(proof)
    return rows
