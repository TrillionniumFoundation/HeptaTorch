#!/usr/bin/env python3
"""Whole-source inverse adapters for original270 on the exact provided-parent2350 ELF."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/common2019_base270_v1"
sys.path.insert(0, str(ROOT / "tests"))
_path = ROOT / "tests/triangle_write_views_original35_v1/image.py"
_spec = importlib.util.spec_from_file_location("base270_exact2350_image", _path)
image = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = image
_spec.loader.exec_module(image)
image.base.read(_path, "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d")

ORIGINAL = {
    "binding": (ROOT / "tests/common2019_original35_v1/binding.py", "20b4cd09a61762d81fcee61868288f4d73b50db3907ea6303188d9748f5508c6"),
    "admission": (ROOT / "tests/common2019_original35_v1/admission.py", "255f6e5e24f257879fe9b10e22c142380c75ab52b39749c53ae4883e2a1b70d4"),
    "native": (OLD / "run.py", "80e801cc163f69c505a30dcd60bf76720304f86685946f853d30418066015a08"),
    "qualify": (OLD / "qualify.py", "9b64d21a42a045f38e357890136e14d6fb2911d2c4bf9ffdbd75d1ab076211c3"),
    "suite": (OLD / "suite.py", "2897021bdb8095b59b78627b0a5917cfe95b2d9a257184bfaac7cb3b05ff6307"),
}
NEW_BIND = b'''def bind_build(directory, expected, inputs):
    """Rebind every complete original provided-parent2350 cold-build input."""
    directory = Path(directory).resolve(strict=True)
    admitted = EXACT_PROFILE.admit_build(directory, inputs.bind, expected)
    require(admitted["source_sha256"] == SOURCE and admitted["native_sha256"] == IMAGE
            and admitted["functions"] == 2350 and len(admitted["units"]) == 42,
            "exact complete selected2350 image and42 native units")
    source = inputs.bind(directory / "runtime.hepta", SOURCE)
    inputs.bind(directory / "heptatorch", IMAGE)
    matches = FUNCTION.findall(source)
    bodies = {name.decode(): body for body, name in matches}
    require(len(bodies) == len(matches) == 2350, "all unique exact2350 source bodies")
    raw = inputs.bind(directory / "build.json", expected)
    built = dict(admitted, units=42, units_planned=42,
                 complete_core_bodies_matched=len(bodies), actual_build_sha256=sha(raw),
                 original35_runtime_qualified_by_build_admission=False)
    return built, bodies
'''


def original_inputs():
    lock = json.loads(image.base.read(HERE / "original-inputs.json"))
    for relative, pin in lock["sources"].items():
        raw = image.base.read(ROOT / relative, pin["sha256"])
        image.base.need(image.base.identity(raw) == pin, "entire exact original dependency: " + relative)
    return lock


def derive(kind):
    path, expected = ORIGINAL[kind]
    raw = image.base.read(path, expected)
    verify_old = b"from common2019_base270_v1.verify_migration import verify"
    verify_new = b"from triangle_write_views_base270_v1.adapter import verify"
    if kind == "binding":
        edits = [
            (b"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6", image.SOURCE.encode(), 1, "exact full2350 HIA identity"),
            (b"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c", image.IMAGE.encode(), 1, "exact full2350 ELF identity"),
            (image.base.function_span(raw, "bind_build"), NEW_BIND.rstrip(b"\n"), 1, "strict complete provided-parent2350 paired-build admission"),
        ]
        allowed = {"bind_build"}
    elif kind == "admission":
        edits = [(b"FUNCTIONS, UNITS = 2019, 37", b"FUNCTIONS, UNITS = 2350, 42", 1, "actual2350 image census; every original qualifier function remains identical")]
        allowed = set()
    elif kind == "native":
        edits = [
            (verify_old, verify_new, 1, "verify both the exact original migration and this whole2350 adapter"),
            (b"ROOT / 'tests/common2019_runtime_regressions_v1/build_admission.py'", b"ROOT / 'tests/triangle_write_views_base270_v1/adapter.py'", 2, "record the actually installed complete2350 admission producer"),
            (b"    state = source_tag(bodies, 'init_state', 'state_header')",
             b"    require(sha(bodies['state_header']) == '53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86'\n"
             b"            and sha(bodies['ua2019_state_header']) == '2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb',\n"
             b"            'exact actual2350 state_header and its original delegated checker bodies')\n"
             b"    state = source_tag(bodies, 'init_state', 'ua2019_state_header')", 1,
             "unchanged original tag equality check against the byte-pinned actual2350 delegated header"),
        ]
        allowed = {"main", "make_bindings"}
    elif kind == "qualify":
        edits = [
            (verify_old, verify_new, 1, "same complete executed adapter proof as the native runner"),
            (b'build["functions"]==2019 and build["units_planned"]==37,"exact2019 complete image"', b'build["functions"]==2350 and build["units_planned"]==42,"exact2350 complete image"', 1, "only new image metadata admission; full original270 reader retained"),
        ]
        allowed = {"main"}
    elif kind == "suite":
        edits = [
            (verify_old, verify_new, 1, "complete original and exact2350 source inverses"),
            (b'common=["--build-directory",str(build),"--expected-build-sha256",a.expected_build_sha256]', b'common=["--admission-config",str(EXACT_CONFIG),"--build-directory",str(build),"--expected-build-sha256",a.expected_build_sha256]', 1, "explicit same configuration in both actual child processes"),
        ]
        allowed = {"main"}
    body, proof = image.base.edited(raw, edits, allowed_functions=allowed)
    proof.update(schema="heptatorch.exact2350.original270-complete-source-inverse.v1",
        gate=kind, source_sha256=image.SOURCE, native_sha256=image.IMAGE,
        original_path=str(path.relative_to(ROOT)), original_cases=270, original_frames=284,
        numerical_owner_error_tolerance_or_population_predicates_modified=False,
        accepted_parent_mode=image.MODE, inherited_PASS_transferred=False)
    return body, proof


def planned():
    files = {}
    for kind in ORIGINAL:
        body, proof = derive(kind)
        files[kind + "-derived.py"] = body
        files[kind + "-inverse.json"] = image.json_bytes(proof)
    body, proof = image.derive()
    files["exact2350-derived-profile.py"] = body
    files["exact2350-profile-inverse.json"] = image.json_bytes(proof)
    return files


def verify():
    lock = original_inputs()
    original = image.base.load(OLD / "verify_migration.py", "exact2350_original270_original_migration")
    historical = original.verify()
    return dict(schema="heptatorch.exact2350.original270-source-admission.v1",
        status="PASS_COMPLETE_ORIGINAL270_AND_EXACT2350_ADMISSION_SOURCE_INVERSES",
        original_migration=historical, new_derivations={kind: derive(kind)[1] for kind in ORIGINAL},
        exact_image_profile_inverse=image.derive()[1], original_inputs=lock,
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        cases=270, frames=284, native_sessions=270, refusal_pairs=14)


def install(config_path):
    config_path = Path(config_path).resolve(strict=True)
    config = json.loads(image.base.read(config_path))
    need = image.base.need
    need(config["schema"] == image.CONFIG_SCHEMA and config["image_admission"] == image.KIND, "exact provided-parent2350 configuration only")
    need(Path(config["original_repository"]).resolve(strict=True) == ROOT, "all original producers in this exact independent tree")
    for name, raw in planned().items():
        pin = config["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        need(path == Path(config["derivations_directory"]).resolve(strict=True) / name and
             image.base.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")} and
             image.base.read(path, pin["sha256"]) == raw and config["producers"][str(path)] == image.base.identity(raw),
             "every entire actual executed derivation equals its separately retained bytes")
    profile_module = image.install(config_path)
    profile = profile_module.Profile(config_path)
    body, unused = derive("binding")
    binding = image.base.module(body, ORIGINAL["binding"][0], "binding", dict(EXACT_PROFILE=profile))
    body, unused = derive("admission")
    admission = image.base.module(body, ORIGINAL["admission"][0], "admission")
    need(binding.SOURCE == admission.SOURCE == image.SOURCE and
         binding.IMAGE == admission.IMAGE == image.IMAGE and admission.FUNCTIONS == 2350 and admission.UNITS == 42,
         "same exact image bound before any original gate imports")
    return config_path


def entry(kind):
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    image.base.need(__debug__ and not sys.flags.optimize and sys.flags.dont_write_bytecode, "all original assertions active and no bytecode writes")
    config = install(args.admission_config)
    body, unused = derive(kind)
    filename = {"native": "run.py", "qualify": "qualify.py", "suite": "suite.py"}[kind]
    driver = image.base.module(body, HERE / filename, "exact2350_original270_" + kind, dict(EXACT_CONFIG=config))
    sys.argv = [str(HERE / filename)] + rest
    return driver.main()
