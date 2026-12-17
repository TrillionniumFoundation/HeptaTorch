"""Whole-file reversible wrappers for original76 on the actual2537 image."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = HERE.with_name("triangle_integrated_original35_v1")
UTILITY = COMMON / "admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
ORIGINALS = {
    "entry": ("ci_entry.py", "b59715ae7a34cb8b3e7d78ca01efca24d80177299a8967dc88cd62ab565d0f93"),
    "run": ("legacy76_suite.py", "69afda1b9265f6bd33ce57f8805aebc4d7f6a7d5794ac8181dcafba90c8df9a8"),
}
_spec = importlib.util.spec_from_file_location("original76_exact2537_whole_inverse_utility", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive(name):
    utility.need(name in ORIGINALS, "one complete original76 coordinator or entry wrapper")
    filename, pin = ORIGINALS[name]
    raw = utility.read(COMMON / filename, pin)
    current, edits = raw, []

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     "unique complete original76 admission edit: " + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if name == "entry":
        edit(b"import ci_admission", b"import binding", "load the separate complete2537 image binding", 1)
        edit(b"admission = ci_admission.install(args.admission_config)",
             b"admission = binding.install(args.admission_config)",
             "install the full unchanged2537 Profile before importing either original driver", 1)
        edit(b"script = Path(__file__).resolve().with_name(DRIVERS[args.driver])",
             b"script = binding.COMMON / DRIVERS[args.driver]",
             "execute the whole byte-pinned historical driver in its original source directory", 1)
    else:
        edit(b"2322", b"2537", "the actual image identity, labels and function count")
        edit(b"import admission\nimport ci_admission",
             b"import binding\nadmission = binding.image.base\nimage = binding.image",
             "reuse the complete frozen2537 image admission and original inverse utilities", 1)
        edit(b"admission.SOURCE", b"image.SOURCE", "the actual complete2537 HIA source")
        edit(b"admission.IMAGE", b"image.IMAGE", "the actual complete2537 linked executable")
        edit(b'''        for name in ("admission.py", "f32.py", "f32_replay.py", "legacy76.py",
                     "legacy76_explicit.py", "legacy76_read.py", "legacy76_suite.py",
                     "ci_admission.py", "ci_entry.py"):
            path = scripts / name
            raw = inputs.bind(path)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / name).write_bytes(raw)''',
             b'''        for index, path in enumerate(binding.source_paths()):
            raw = inputs.bind(path)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / (f"{index:03d}-" + path.name)).write_bytes(raw)''',
             "retain every executed new and preceding complete producer without transferring old qualifications", 1)
        edit(b'            repository / "tools/current_runtime/triangle_integrated_v1/recheck.py",\n'
             b'            "--build-report", build_report, "--native-sha256", image.IMAGE,',
             b'            binding.RECHECKER,\n'
             b'            "--build-report", build_report, "--source-sha256", image.SOURCE,\n'
             b'            "--native-sha256", image.IMAGE,',
             "execute the entire frozen eleven-stage2537 build reader", 1)
        edit(b"PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK",
             b"PASS_COMPLETE_EXTENSIONS2537_BUILD_RECHECK",
             "require the actual complete2537 build report schema and outcome", 1)
        edit(b"default_contract = ci_admission.validate_default(recheck, build_report, inputs.bind)",
             b"default_contract = image.validate(recheck, build_report, inputs.bind)",
             "all45 fresh units,46 processes, eleven source inverses and complete2414 ancestry", 1)
        edit(b'        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)',
             b'''        admission.need(top["source"]["sha256"] == image.SOURCE
                       and top["native"]["sha256"] == image.IMAGE,
                       "the selected outer build is the independently admitted actual image")
        build = (build_report.parent / "native").resolve(strict=True)
        executed = {}
        for name, raw in binding.planned().items():
            path = output / "derivations" / name
            path.write_bytes(raw)
            pin = admission.identity(inputs.bind(path))
            producers[str(path)] = pin
            executed[name] = dict(path=str(path), **pin)''',
             "bind the actual native directory and every complete executed admission wrapper inverse", 1)
        edit(b'config = dict(schema="heptatorch.integrated2537.original35-admission-config.v1",',
             b'config = dict(schema=image.CONFIG_SCHEMA, original76_admission=binding.KIND,',
             "select the explicit original76 route and complete exact2537 profile", 1)
        edit(b"ci_admission=ci_admission.KIND,",
             b"image_admission=image.KIND, executed_derivations=executed,",
             "retain the full image contract and all actual derived source files", 1)
        edit(b"paired_build_report=dict(", b"outer_build_report=dict(",
             "the actual single candidate retains complete paired2414 ancestry", 1)
        edit(b'scripts / "ci_entry.py"', b'scripts / "entry.py"',
             "use the separately derived complete original76 entry wrapper", 2)
        edit(b'                       and native["failed_cases"] == 0\n',
             b'''                       and native["failed_cases"] == 0
                       and native["source_sha256"] == image.SOURCE
                       and native["native_sha256"] == image.IMAGE
                       and native["functions"] == image.FUNCTIONS and native["native_units"] == image.UNITS
                       and native["actual_build_sha256"] == build_sha
''', "also bind the complete native result to the actual2537 source and45-unit image", 1)
        edit(b'                       and readback["counts"]["cases"] == 76\n',
             b'''                       and readback["counts"]["cases"] == 76
                       and readback["source_sha256"] == image.SOURCE
                       and readback["native_sha256"] == image.IMAGE
''', "the unchanged captured-Owner reader must name the same actual image", 1)
        edit(b'''        for path, pin in list(inputs.rows.items()):
            admission.need(admission.identity(inputs.bind(Path(path), pin["sha256"])) == pin,''',
             b'''        after_path = output / "complete-build-recheck-after.json"
        run("fresh-complete-build-recheck-after", flags + [binding.RECHECKER,
            "--build-report", build_report, "--source-sha256", image.SOURCE,
            "--native-sha256", image.IMAGE, "--output", after_path], 300)
        after = json.loads(inputs.bind(after_path))
        admission.need(after == recheck,
                       "the complete build and every source/native/ancestor input are unchanged after both gates")
        admission.need(image.validate(after, build_report, inputs.bind) == default_contract,
                       "same complete actual image admission after original native and pure record review")
        for path, pin in list(inputs.rows.items()):
            admission.need(admission.identity(inputs.bind(Path(path), pin["sha256"])) == pin,''',
             "fresh full post-execution build admission supplements every original input predicate", 1)
        edit(b'''            native_report=admission.identity(native_raw), readback_report=admission.identity(readback_raw),''',
             b'''            complete_build_recheck_after=dict(path=str(after_path), **admission.identity(inputs.bind(after_path))),
            native_report=dict(path=str(output / "native/report.json"), **admission.identity(native_raw)),
            readback_report=dict(path=str(output / "readback/report.json"), **admission.identity(readback_raw)),
            all_eleven_source_inverses_and_original_native_predicates_rechecked=True,
            native_image_units=image.UNITS,
            historical_unadapted_classification=dict(cases=76, passed=61, failed=15,
                fixed_report_sha256="8157ac0629144f9595eeb88a967467cdddab4b317c23b52db6b3d4dd50eff2e6",
                executed_again_here=False, reclassified=False),''',
             "retain exact artifacts and distinguish the old61/15 failure from this separate explicit-getter run", 1)
    body, proof = utility.edited(raw, edits, allowed_functions={"main"})
    utility.need(body == current, "whole executed original76 wrapper equals only the declared edits")
    proof.update(schema="heptatorch.extensions2537.original76-wrapper-inverse.v3",
        wrapper=name, original_path=str(COMMON / filename), complete_previous_file_recovered=True,
        original76_native_numeric_owner_rollback_and_lifetime_functions_modified=False,
        original76_captured_record_reader_modified=False,
        original_explicit_getter_adapter_modified=False,
        actual_explicit_getter_query_sites=5, original_expected_values_or_tolerances_modified=False,
        original_case_population=[26, 32, 14, 4], previous_runtime_PASS_transferred=False,
        historical_unadapted_FAIL15_reclassified=False,
        per_frame_two_endpoint_capture_claimed=False,
        missing_intermediate_Owner_states_reconstructed=False)
    return body, proof


def files():
    rows = {}
    for name in ORIGINALS:
        body, proof = derive(name)
        stem = "original76-2537-v3-" + name
        rows[stem + "-derived.py"] = body
        rows[stem + "-inverse.json"] = (
            json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    return rows


def execute(name, namespace):
    body, inverse = derive(name)
    namespace["WHOLE_ORIGINAL76_WRAPPER_INVERSE"] = inverse
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2537",
                 "exec", dont_inherit=True, optimize=0), namespace)
