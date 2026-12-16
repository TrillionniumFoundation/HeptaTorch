"""Whole-file inverses of the complete original historical gate and reader."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/triangle_write_views_original_historical_v2"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
IMAGE_SHA = "32584075ca38680e785f192ebbb534bf969a5f5a848bb97ee4119c31e20ea38f"
PINS = {
    "entry": "2c18f216d7a9ffc8fffc02db5c2183da4edd7962a8d75f1dbae06bdd30f6625d",
    "run": "b609c606be596866e8774defda3e080b1f0da8e40e3be7ac6afd422d353ad223",
    "read": "38e3da44dca58e8ab73bba3f5644619d2863579d3c9bb9503bf23e42e966fad9",
}
ALLOWED = {
    "entry": {"proof_fields", "derive_profile", "derive_driver", "planned", "install", "final_qualifier"},
    "run": {"main"},
    "read": {"main"},
}
_spec = importlib.util.spec_from_file_location("legacy2506_complete_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive(name):
    utility.need(name in PINS, "one complete original historical wrapper")
    raw = utility.read(OLD / (name + ".py"), PINS[name])
    utility.read(HERE / "image.py", IMAGE_SHA)
    edits, current = [], raw

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     "only the exact declared wrapper change: " + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if b"2350" in current:
        edit(b"2350", b"2506", "actual image labels and explicit function census")
    if name == "entry":
        edit(b'IMAGE_PATH = HERE.parent / "triangle_write_views_original35_v1/image.py"',
             b'IMAGE_PATH = HERE / "image.py"', "select the independent exact2506 image admission", 1)
        edit(b"6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d",
             IMAGE_SHA.encode(), "pin every byte of the new image admission", 1)
        edit(b"functions=2506, units=42", b"functions=2506, units=45", "actual native unit dimension", 1)
        edit(b"actual42", b"actual45", "actual unit diagnostic only")
        edit(b"    return rows\n", b"    rows.update(LEGACY_PROFILE_FILES())\n    return rows\n",
             "retain all complete original wrapper inverses with every execution", 1)
    elif name == "run":
        edit(b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             b'        for index, path in enumerate(image.producer_paths()):\n'
             b'            producer(path, f"complete-successor-producer-{index:03d}-{path.name}")\n'
             b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             "whole new and preceding executed producer census", 1)
        edit(b'        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"',
             b'        rechecker = HERE / "build_recheck.py"',
             "invoke the unchanged full2506 source/native/paired-ancestor reader", 1)
        edit(b'        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)',
             b'        build = (build_report.parent / "native").resolve(strict=True)',
             "select the actual45-unit candidate bound by the complete outer build", 1)
        edit(b"paired_build_report=dict(", b"outer_build_report=dict(",
             "honest single candidate receipt naming; paired2414 ancestry remains independently checked", 1)
        edit(b"whole same-image paired build proof unchanged after original gates",
             b"whole same-image2506 build and paired2414 ancestry unchanged after original gates",
             "actual build scope diagnostic", 1)
    body, proof = utility.edited(raw, edits, allowed_functions=ALLOWED[name])
    utility.need(body == current, "whole executed wrapper equals exactly the declared edits")
    proof.update(schema="heptatorch.extensions2506.legacy-wrapper-inverse.v1", wrapper=name,
                 original_path=str(OLD / (name + ".py")),
                 original_functional_case_owner_error_and_replay_predicates_unchanged=True,
                 original_dtype_FAILURE_records_preserved=True,
                 original_denominators={"bool27": {"cases": 27, "sessions": 36},
                                        "integral24": {"cases": 24, "sessions": 29, "reference_events": 260}},
                 original_sources_modified=False, previous_qualification_transferred=False,
                 numerical_execution_by_derivation=False)
    return body, proof


def profile_files():
    import json
    files = {}
    for name in PINS:
        body, proof = derive(name)
        files["legacy2506-" + name + "-derived.py"] = body
        files["legacy2506-" + name + "-inverse.json"] = (
            json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    return files


def execute(name, namespace):
    body, proof = derive(name)
    namespace.update(LEGACY_PROFILE_FILES=profile_files, WHOLE_LEGACY_WRAPPER_INVERSE=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2506",
                 "exec", dont_inherit=True, optimize=0), namespace)
