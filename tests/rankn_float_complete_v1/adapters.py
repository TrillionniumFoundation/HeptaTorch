"""Successor adapters reconstructed after local executor loss; ai395-v1."""
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = HERE.parent / "rankn_float_core_v1"
COMPARE = HERE.parent / "rankn_float_compare_v1"
GENERIC = "tests/rankn_float_integration_v1/build_binding.py"
REVISION = "ai395-v1"
PINS = {'tests/rankn_float_core_v1/qualify.py': '1b7c0cd0d5771f4edcbc756793564f38971b9a53afb599bcefc6189d9df9ba5e', 'tests/rankn_float_core_v1/check_build.py': '40e715904acf21a18ca6b02d9998274f0ffcd884794b1a2333121b932db81b51', 'tests/rankn_float_core_v1/compare_reference.py': '5afbe3fed6d9a82640441354cda045638b70864469fd56e4b5bafb1fc89945ac', 'tests/rankn_float_core_v1/controls.py': '5db9023e538bd1bfb0e60d05a5ebf26f50d2acf7bc3b8a368ec0737a9fc181f2', 'tests/rankn_float_integration_v1/build_binding.py': 'd951d79da69efb4667dd13017051281a9326cfb151e2ec470697da7195e42c6e', 'tests/rankn_float_arithmetic_v1/check_build.py': '6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444', 'tests/rankn_float_compare_v1/cases.py': 'a6bcad454251bdee89a86b4bee8ec811d3cad0e32f4211ee718f37f550f8891e', 'tests/rankn_float_compare_v1/check_build.py': '0993951f913bdf2896263bd2996134da9b9dce90943cf52ad37807306d60e74d', 'tests/rankn_float_compare_v1/controls.py': 'f7262354209b7bf1bf77654bba4d99bed67205b3bc3107de499cf25b407c676d', 'tests/rankn_float_compare_v1/native.py': 'a1a38b87efda7245dcf35c3fb98f7db79f5bb94fad3c61e0286d8539454603c8', 'tests/rankn_float_compare_v1/reference.py': '634e5805865de185cb4b8e36279ac5f55b6b0d8db3ab0fd8bf0b7cccedf03d49', 'tests/rankn_float_compare_v1/replay.py': '8bce0005fd78728fa337b54e4489c0d4cf6df8b7845cfa9338c3e0c7e621496d'}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def load(path, name):
    path = Path(path)
    raw = path.read_bytes()
    relative = str(path.resolve().relative_to(ROOT))
    if relative in PINS:
        need(sha(raw) == PINS[relative], "entire frozen helper: " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def inventory():
    result = dict(PINS)
    for relative, digest in result.items():
        need(sha((ROOT / relative).read_bytes()) == digest, "entire frozen dependency: " + relative)
    for path in sorted(HERE.glob("*.py")):
        result[str(path.relative_to(ROOT))] = sha(path.read_bytes())
    result[str((HERE / "references.json").relative_to(ROOT))] = sha((HERE / "references.json").read_bytes())
    return result

def binding(profile):
    generic = load(ROOT / GENERIC, "complete_registered_build_selector")
    reader = generic.reader_for(profile)
    def bind_build(report, binary):
        value = generic.bind_build(profile, report, binary)
        value["profile_registry_sha256"] = sha(generic.REGISTRY.read_bytes())
        value["successor_adapter_sha256"] = sha(Path(__file__).read_bytes())
        value["recovery_revision"] = REVISION
        return value
    return SimpleNamespace(bind_build=bind_build, Inputs=reader.Inputs,
                           document=reader.document, identity=reader.identity)

def core(profile):
    q = load(CORE / "qualify.py", "unchanged_core_family_controller")
    original_module, original_inputs = q.module, q.inputs
    binder = binding(profile)
    def module(path, name):
        if Path(path).resolve() == CORE / "check_build.py":
            return binder
        return original_module(path, name)
    def inputs(family):
        parent, samples, sources = original_inputs(family)
        sources.update(inventory())
        return parent, samples, sources
    def status(family, replay=False):
        return ("PASS_ALL" + str(q.PROFILES[family]["cases"]) + "_" + family.upper()
                + "_ON_" + profile.upper() + ("_PHYSICAL_REPLAY" if replay else ""))
    q.module, q.inputs, q.status = module, inputs, status
    return q

def scope(profile, family):
    return dict(registered_profile=profile, family=family, recovery_revision=REVISION,
                original_numerical_and_lifecycle_predicates_preserved=True,
                constructor_domain_transition_explicit=family == "controls",
                complete_build_source_objects_tools_processes_and_image_bound=True,
                inherited_parent_acceptance_transferred=False,
                adapter_sha256=sha(Path(__file__).read_bytes()))

def fixed_reference(family, directory):
    records = json.loads((HERE / "references.json").read_bytes())[family]
    directory = Path(directory).resolve(strict=True)
    need({path.name for path in directory.iterdir()} == set(records), "entire fixed reference directory")
    for name, expected in records.items():
        raw = (directory / name).read_bytes()
        need(sha(raw) == expected["sha256"] and len(raw) == expected["bytes"],
             "fixed actual Torch record: " + family + "/" + name)
    return records

def write(path, value, exclusive=True):
    with Path(path).open("x" if exclusive else "w") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")

def core_reference(profile):
    original = load(CORE / "compare_reference.py", "unchanged_native_torch_join")
    original.readers = lambda: (core(profile), binding(profile))
    return original
