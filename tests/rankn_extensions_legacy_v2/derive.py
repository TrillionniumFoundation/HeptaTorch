"""Whole-file reversible admission of the complete original F32 seventeen gate."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/triangle_write_views_original_f32_v1"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
IMAGE_SHA = "c415e6524c60513713b947bb75428bf684be1dbebbb16e45ecda6edfa6de1f08"
PINS = {
    "entry": "34d6b5133479abfb0a59a1831eea135c83e24eff4e27e9bdbc2572725139d3ad",
    "run": "93f644c6d4c6014cb92af7d57f90ba1659656478cdc9cdc549a45a1911f129c6",
}
ALLOWED = {
    "entry": {"derive_native", "derive_replay", "planned", "install", "main"},
    "run": {"main"},
}
_spec = importlib.util.spec_from_file_location("legacy2537_full_f32_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive(name):
    utility.need(name in PINS, "one entire original F32 native-and-replay wrapper")
    raw = utility.read(OLD / (name + ".py"), PINS[name])
    utility.read(HERE / "image.py", IMAGE_SHA)
    current, edits = raw, []

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     "only the complete declared F32 wrapper edit: " + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    edit(b"2350", b"2537", "actual source, native-image labels and function census")
    if name == "entry":
        edit(b'IMAGE_PATH = HERE.parent / "triangle_write_views_original35_v1/image.py"',
             b'IMAGE_PATH = HERE / "image.py"', "the separate complete exact2537 image admission", 1)
        edit(b"6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d",
             IMAGE_SHA.encode(), "pin the complete new image adapter", 1)
        edit(b'b"require(FUNCTIONS == 2537 and UNITS == 42 and sha(source800) == ORIGINAL800_SOURCE",',
             b'b"require(FUNCTIONS == 2537 and UNITS == 45 and sha(source800) == ORIGINAL800_SOURCE",',
             "all45 actual fresh units while retaining the original2322 source of the derivation", 1)
        edit(b"    return rows\n", b"    rows.update(LEGACY_PROFILE_FILES())\n    return rows\n",
             "retain every entire executed coordinator and build-reader inverse", 1)
    else:
        edit(b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             b'        for index, path in enumerate(image.producer_paths()):\n'
             b'            producer(path, f"complete-successor-producer-{index:03d}-{path.name}")\n'
             b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             "bind the complete new and preceding producer files", 1)
        edit(b'        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"',
             b'        rechecker = HERE / "build_recheck.py"',
             "fresh independent eleven-stage complete-build reading before and after both gates", 1)
        edit(b'        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)',
             b'        build = (build_report.parent / "native").resolve(strict=True)',
             "the actual selected native directory of the fully admitted cumulative build", 1)
        edit(b"paired_build_report=dict(", b"outer_build_report=dict(",
             "identify the single actual candidate while retaining full paired2414 ancestry", 1)
        edit(b"all paired build inputs, complete products and records unchanged after both gates",
             b"all candidate and paired2414 ancestry inputs, complete products and records unchanged after both gates",
             "describe the actual complete native build scope", 1)
    body, proof = utility.edited(raw, edits, allowed_functions=ALLOWED[name])
    utility.need(body == current, "whole executed wrapper equals exactly all declared admission changes")
    proof.update(schema="heptatorch.extensions2537.original-f32-wrapper-inverse.v2", wrapper=name,
                 original_path=str(OLD / (name + ".py")),
                 original_case_numeric_owner_rollback_and_failure_predicates_unchanged=True,
                 original_complete_owner_replay_function_unchanged=True,
                 original_expected_values_or_tolerances_modified=False,
                 original_reports_or_sources_modified=False,
                 denominator=dict(cases=17, sessions=33, frames=8194),
                 previous_runtime_qualification_transferred=False,
                 numerical_execution_by_source_derivation=False)
    return body, proof


def profile_files():
    rows = {}
    for name in PINS:
        body, proof = derive(name)
        rows["legacy2537-" + name + "-derived.py"] = body
        rows["legacy2537-" + name + "-inverse.json"] = (
            json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    path = HERE / "build_recheck.py"
    spec = importlib.util.spec_from_file_location("legacy2537_planned_complete_build_rechecker", path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    body, proof = checker.derive()
    rows["legacy2537-build-reader-derived.py"] = body
    rows["legacy2537-build-reader-inverse.json"] = (
        json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    return rows


def execute(name, namespace):
    body, inverse = derive(name)
    namespace.update(LEGACY_PROFILE_FILES=profile_files, WHOLE_F32_WRAPPER_INVERSE=inverse)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2537",
                 "exec", dont_inherit=True, optimize=0), namespace)
