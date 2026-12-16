"""Reversibly specialize the complete frozen Current35 profile for exact 2455."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_current35_v1"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
NATIVE = "f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb"
CONTRACT_SHA = "c3c3fe22ecf4206dc62f866dbe0d71f9c251d451fb1b03a007ccf36cffcdf661"
CHECKER_SHA = "8266dad729356c46932178706173a777c9346b389e06366f204ad4ff996166a6"
PINS = {
    "image": "444566a03994fa58e3a41acc8780c0e2b90877be6d9cbe34ff0638b8d9d8a44e",
    "contract": "3a62646cf529a6fcc11f0511633d9bb6dfa4412f38ffb4d23813172ac475e3c8",
    "adapter": "bea22b4f0e9ee76babcc42ca24619bc397de8e55200c94f71a37c85ef5dc01d7",
    "supervise": "7db929994b94acf0afea8a9ebc9aa1f4dad848cf12f0a5877a433e5184649249",
    "run": "bd8f4c7d172514a685176a6552d2c750e95d209204dc11998e96ecb2e7714a15",
    "worker": "47cb0bb7e5481dd73c689a5683fa16c7fc2df49f9717b77f45ead1c02263dfc0",
    "replay": "bb98bcd67292fac882b8b09b6f7ae385631afe940c8dd0ca3be7c8cb8afe3f4a",
    "negative": "5a00a8dcb577eed0b4a0d076131c791c66823d2b541bdbb0b1d9348cb183aa27",
    "freeze": "8292b5e89804f56eedc2aaefce1f80dfadb526460d1d6b754ca96abf49469227",
}
ALLOWED = {
    "image": {"checked", "validate", "Profile"},
    "contract": {"derive", "verify"},
    "adapter": {"derive", "planned", "verify", "install", "entry"},
    "supervise": {"derive", "main"},
    "run": set(), "worker": set(),
    "replay": {"derive", "main"},
    "negative": {"derive", "main"},
    "freeze": {"main"},
}
spec = importlib.util.spec_from_file_location("extensions2455_current35_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive(name):
    raw = utility.read(OLD / (name + ".py"), PINS[name])
    edits, current = [], raw

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     "one declared complete profile substitution: " + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if b"rankn_extensions_current35_v1" in current:
        edit(b"rankn_extensions_current35_v1", b"rankn_extensions_current35_v2",
             "only the explicit independent current-profile import and source directory")
    if b"2434" in current:
        edit(b"2434", b"2455", "only the selected image census and diagnostic labels")
    if b"readonly2455" in current:
        edit(b"readonly2455", b"extensions2455", "name the complete six-stage profile")
    if b"READONLY2455" in current:
        edit(b"READONLY2455", b"EXTENSIONS2455", "name the complete six-stage qualification")
    if name == "image":
        edit(b"62c8903386813319231f6ac742eb2e07524c7203c253312d73d870b5eb1a9da9",
             SOURCE.encode(), "the complete actual2455 source identity", 1)
        edit(b"f2a289a250da81e2474ab87c17fd71ea1a192ae60600133fbcba94af36682aa9",
             NATIVE.encode(), "the complete actual2455 linked image identity", 1)
        edit(b"-current35-v1", b"-current35-v2", "explicit new profile selection", 1)
    elif name == "contract":
        edit(b"3d0f9fa6fd4f149775a32d1a3de0b20f6ce316c1fba568dacb9cf31d882b92b0",
             CONTRACT_SHA.encode(), "whole current contract with identical closure and inverse fields", 1)
    elif name == "adapter":
        edit(b"    files = {}", b"    files = _profile_files()",
             "retain every complete executed profile specialization and inverse", 1)
        edit(b"                numerical_or_Owner_comparator_changed=False, native_executed=False, Torch_executed=False)",
             b"                profile_adapter_inverses=_profile_proofs(),\n"
             b"                numerical_or_Owner_comparator_changed=False, native_executed=False, Torch_executed=False)",
             "bind the whole preceding profile in the original before and after verification", 1)
    elif name == "supervise":
        edit(b"50028e406961865846f2e6997861acbdd9add5d0ce0862fc4d518164252ce798",
             CHECKER_SHA.encode(), "pin the full six-stage build and original paired ancestry rechecker", 1)
        edit(b'"source-admission", "parent-build-report", "output"',
             b'"source-admission", "build-report", "output"',
             "require the explicit complete final build report", 1)
        edit(b'"--parent-build-report", str(a.parent_build_report.resolve(strict=True))',
             b'"--build-report", str(a.build_report.resolve(strict=True))',
             "pass the actual whole six-stage receipt to both independent build readbacks", 1)
    elif name == "replay":
        edit(b'EXECUTED_WRAPPER_PATHS=(Path(__file__).resolve(), HERE / "image.py", image.BASE)',
             b'EXECUTED_WRAPPER_PATHS=tuple(_profile_inputs()) + (Path(__file__).resolve(), HERE / "image.py", image.BASE)',
             "rebind all executed profile derivations and frozen ancestors during pure replay", 1)
    elif name == "negative":
        edit(b'EXECUTED_WRAPPER_PATHS=(Path(__file__).resolve(), HERE / "replay.py", HERE / "image.py", image.BASE)',
             b'EXECUTED_WRAPPER_PATHS=tuple(_profile_inputs()) + (Path(__file__).resolve(), HERE / "replay.py", HERE / "image.py", image.BASE)',
             "rebind every actual wrapper and ancestor during both unchanged corruption controls", 1)
    body, proof = utility.edited(raw, edits, allowed_functions=ALLOWED[name])
    utility.need(body == current, "complete profile specialization equals every declared edit")
    proof.update(schema="heptatorch.extensions2455.current35-profile-inverse.v1", adapter=name,
                 source_sha256=SOURCE, native_sha256=NATIVE,
                 original_35_case_population_6344_frames_and_all_expectations_unchanged=True,
                 original_Owner_controls_and_private_reference_custody_unchanged=True,
                 original_graph_retention_and_recorded_heap_limits_preserved=True,
                 inherited_PASS_transferred=False)
    return body, proof


def contract_inverse():
    original = utility.read(OLD / "source-contract.json",
                            "3d0f9fa6fd4f149775a32d1a3de0b20f6ce316c1fba568dacb9cf31d882b92b0")
    edits = ((b"readonly2434", b"extensions2455"),
             (b"62c8903386813319231f6ac742eb2e07524c7203c253312d73d870b5eb1a9da9", SOURCE.encode()),
             (b"f2a289a250da81e2474ab87c17fd71ea1a192ae60600133fbcba94af36682aa9", NATIVE.encode()),
             (b'"functions": 2434', b'"functions": 2455'))
    current = original
    for before, after in edits:
        utility.need(current.count(before) == 1 and after not in current,
                     "only explicit whole source-contract metadata")
        current = current.replace(before, after)
    utility.need(current == utility.read(HERE / "source-contract.json", CONTRACT_SHA),
                 "entire selected contract equals the declared identity-only derivation")
    inverse = current
    for before, after in reversed(edits):
        utility.need(inverse.count(after) == 1, "one complete inverse contract site")
        inverse = inverse.replace(after, before)
    old, new = json.loads(original), json.loads(current)
    changed = {key for key in old if old[key] != new[key]}
    utility.need(inverse == original and old.keys() == new.keys()
                 and changed == {"schema", "source_sha256", "native_sha256", "functions"},
                 "every original closure, opcode allowlist, graph reset and ViewInfo inverse field remains exact")
    return dict(original=utility.identity(original), derived=utility.identity(current),
                complete_original_inverse=True, changed_fields=sorted(changed),
                readonly_closures_changed=False, graph_reset_and_viewinfo_predicates_changed=False)


def profile_proofs():
    return dict(modules={name: derive(name)[1] for name in PINS}, source_contract=contract_inverse())


def profile_files():
    files = {}
    for name in PINS:
        body, proof = derive(name)
        files["profile-" + name + "-derived.py"] = body
        files["profile-" + name + "-inverse.json"] = (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode()
    files["profile-source-contract-inverse.json"] = (json.dumps(contract_inverse(), indent=2, sort_keys=True) + "\n").encode()
    return files


def profile_inputs():
    paths = [Path(__file__).resolve(), UTILITY, HERE / "build_recheck.py", HERE / "source-contract.json",
             OLD / "source-contract.json"]
    for name, expected in PINS.items():
        path = OLD / (name + ".py")
        utility.read(path, expected)
        paths.extend((path, HERE / (name + ".py")))
    utility.read(HERE / "build_recheck.py", CHECKER_SHA)
    contract_inverse()
    return paths


def execute(name, namespace):
    body, proof = derive(name)
    namespace.update(_profile_files=profile_files, _profile_proofs=profile_proofs,
                     _profile_inputs=profile_inputs, WHOLE_PROFILE_DERIVATION=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2455",
                 "exec", dont_inherit=True, optimize=0), namespace)
