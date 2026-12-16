"""Retain the full Current35 profile and admit only the explicit final2506 image."""
import copy
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_current35_v2"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
DERIVER_SHA = "604e3b68430dc1f52f75629da6ff73da8d303bb3f57643303c9983c751ebf5ca"
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
NATIVE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"
CONTRACT_SHA = "f53a08e18c7ef1b1fc81a037d55f5db9d5115efdbe4ddd60385b84249328a225"
CHECKER_SHA = "3eb6aa614a69629c0e27a497907bc263dd01f8149a880cf26c7727a31327eb23"
CLOSURE = ROOT / "tests/rankn_extensions_current35_v1/closure.py"
CLOSURE_SHA = "3aabe58460449ad9cf8ed4dd0f37f6ab173a8a9b27bfb2d7ba52cc30b780e34f"
PINS = {
    "image": "d99f5f1da3ee98e94ca81892d302f12745e65f405bae399adf58519e2444bc94",
    "contract": "5c9f7c41018b35f6e8c22d2ab13c7f58c7b911d4d2a2f687fceb53dc1c82250c",
    "adapter": "1dd0c5bf4ab8b5d40aeabd59783a7125eee4493c1bf0483442b2fbc72e16a15d",
    "supervise": "98e48d335bacd28f57c04db8f360ce42dd62e5937cddc200f17646fd07bce60b",
    "run": "15db5501c176ea45e03395d03ce33b37a3cad64af514f133e16359893c93be20",
    "worker": "cef12468577114f8b17c3f1223e13a2242984ade30c99c360728ad653f95a310",
    "replay": "d43d4fcb88b2282daebc02dbef67910e20d15c4924a40420fa76901fe7d03bf4",
    "negative": "be5011ef37909306f595e0a8101e5a268e474da9691ed17511cccbff8cd0e4bc",
    "freeze": "7df443da67e2aecffa509b51b2f4cb2ef0218d3c058e1ed32dc7d671c712a398",
}
ALLOWED = {
    "image": {"checked", "validate", "Profile"},
    "contract": {"derive", "verify"},
    "adapter": {"derive", "verify", "install", "entry"},
    "supervise": {"derive", "main"},
    "run": set(), "worker": set(),
    "replay": {"derive", "main"},
    "negative": {"derive", "main"},
    "freeze": {"main"},
}
spec = importlib.util.spec_from_file_location("extensions2506_current35_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
utility.read(OLD / "derive.py", DERIVER_SHA)
spec = importlib.util.spec_from_file_location("extensions2506_previous_current35_profile", OLD / "derive.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def derive(name):
    wrapper = utility.read(OLD / (name + ".py"), PINS[name])
    raw, preceding = previous.derive(name)
    edits, current = [], raw

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     "one declared whole profile substitution: " + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if b"rankn_extensions_current35_v2" in current:
        edit(b"rankn_extensions_current35_v2", b"rankn_extensions_current35_v3",
             "only the independent current profile import and source directory")
    if b"2455" in current:
        edit(b"2455", b"2506", "only the selected function census and explicit image labels")
    if b"six-stage" in current:
        edit(b"six-stage", b"nine-stage", "actual complete source stage diagnostic")
    if name == "image":
        edit(previous.SOURCE.encode(), SOURCE.encode(), "complete final2506 HIA source identity", 1)
        edit(previous.NATIVE.encode(), NATIVE.encode(), "complete final2506 linked native identity", 1)
        edit(b"FUNCTIONS, UNITS = 2506, 44", b"FUNCTIONS, UNITS = 2506, 45",
             "all45 freshly compiled units and their unchanged artifact predicates", 1)
        edit(b"all 44 newly compiled native units", b"all 45 newly compiled native units",
             "actual native unit diagnostic", 1)
        edit(b"-current35-v2", b"-current35-v3", "explicit successor image profile", 1)
    elif name == "contract":
        edit(previous.CONTRACT_SHA.encode(), CONTRACT_SHA.encode(),
             "the whole current contract with freshly regenerated16/97 read-only closures", 1)
        edit(b"b'new[\"units\"] == 44'", b"b'new[\"units\"] == 45'",
             "actual unit count only on the derived side of the original full verifier inverse", 1)
    elif name == "adapter":
        edit(b'len(admitted["units"]) == 44', b'len(admitted["units"]) == 45',
             "the actual45-unit build in the complete original binding body", 1)
        edit(b"all44 freshly compiled native units", b"all45 freshly compiled native units",
             "actual bound unit-count diagnostic", 1)
        edit(b"built = dict(admitted, units=44, units_planned=44,",
             b"built = dict(admitted, units=45, units_planned=45,",
             "propagate the actual45-unit count to all original downstream predicates", 1)
        edit(b"b\"FUNCTIONS, UNITS = 2506, 44\"", b"b\"FUNCTIONS, UNITS = 2506, 45\"",
             "actual unit dimension in the derived complete original report admission", 1)
        edit(b"b'contract[\"units\"] == 44'", b"b'contract[\"units\"] == 45'",
             "actual unit dimension in the derived original source-contract reader", 1)
    elif name == "supervise":
        edit(previous.CHECKER_SHA.encode(), CHECKER_SHA.encode(),
             "the complete nine-stage build and paired2414 ancestry rechecker", 1)
    body, proof = utility.edited(raw, edits, allowed_functions=ALLOWED[name])
    utility.need(body == current, "complete profile source equals every declared edit")
    proof.update(schema="heptatorch.extensions2506.current35-profile-inverse.v1", adapter=name,
                 preceding_complete_profile_inverse=preceding,
                 previous_executed_wrapper=utility.identity(wrapper),
                 source_sha256=SOURCE, native_sha256=NATIVE,
                 original_35_case_population_6344_frames_and_all_expectations_unchanged=True,
                 original_Owner_controls_and_private_reference_custody_unchanged=True,
                 original_graph_retention_and_recorded_heap_limits_preserved=True,
                 inherited_PASS_transferred=False)
    return body, proof


def contract_inverse():
    original = utility.read(OLD / "source-contract.json", previous.CONTRACT_SHA)
    current = utility.read(HERE / "source-contract.json", CONTRACT_SHA)
    utility.read(CLOSURE, CLOSURE_SHA)
    old, new = json.loads(original), json.loads(current)
    fields = {"schema", "source_sha256", "native_sha256", "functions", "units", "readonly_closures"}
    changed = {key for key in old if old[key] != new[key]}
    restored = copy.deepcopy(new)
    for key in fields:
        restored[key] = old[key]
    utility.need(old.keys() == new.keys() and changed == fields
                 and (json.dumps(restored, indent=2) + "\n").encode() == original,
                 "every preceding reviewed contract byte returns outside the six explicit fields")
    utility.need(new["source_sha256"] == SOURCE and new["native_sha256"] == NATIVE
                 and new["functions"] == 2506 and new["units"] == 45,
                 "entire final source and native contract identity")
    expected_counts = {"native_softmin_protocol_public_audit": 16,
                       "rankn_adview_common_private_base": 97}
    utility.need({key: value["functions"] for key, value in new["readonly_closures"].items()}
                 == expected_counts, "fresh actual final2506 read-only closure dimensions")
    original_contract = json.loads(utility.read(
        ROOT / "tests/common2019_original35_v1/source-contract.json",
        "1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"))
    deltas = {}
    for root, closure in new["readonly_closures"].items():
        before = old["readonly_closures"][root]
        allow = set(original_contract["readonly_closures"][root]["opcodes"])
        utility.need(closure["functions"] == len(closure["records"])
                     and set(closure["opcodes"]) <= allow
                     and all(set(row["opcodes"]) <= allow for row in closure["records"].values()),
                     "all complete recorded closures retain the original operation allowlists")
        deltas[root] = dict(
            previous_functions=before["functions"], current_functions=closure["functions"],
            added_functions=sorted(set(closure["records"]) - set(before["records"])),
            removed_functions=sorted(set(before["records"]) - set(closure["records"])),
            changed_retained_functions=sorted(key for key in set(before["records"]) & set(closure["records"])
                                              if before["records"][key] != closure["records"][key]))
    return dict(original=utility.identity(original), derived=utility.identity(current),
                complete_original_inverse=True, changed_fields=sorted(fields),
                preceding_complete_contract_inverse=previous.contract_inverse(),
                readonly_closures_changed=True, actual_closure_deltas=deltas,
                complete_original_closure_probe=utility.identity(utility.read(CLOSURE, CLOSURE_SHA)),
                original_opcode_allowlists_unchanged=True,
                whole_original_verifier_recomputes_all_actual_closures=True,
                graph_reset_and_viewinfo_predicates_changed=False)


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
    paths = [Path(__file__).resolve(), UTILITY, OLD / "derive.py", CLOSURE,
             HERE / "build_recheck.py", HERE / "source-contract.json", *previous.profile_inputs()]
    utility.read(OLD / "derive.py", DERIVER_SHA)
    utility.read(HERE / "build_recheck.py", CHECKER_SHA)
    for name, expected in PINS.items():
        utility.read(OLD / (name + ".py"), expected)
        paths.append(HERE / (name + ".py"))
    contract_inverse()
    return sorted(set(paths))


def execute(name, namespace):
    body, proof = derive(name)
    namespace.update(_profile_files=profile_files, _profile_proofs=profile_proofs,
                     _profile_inputs=profile_inputs, WHOLE_PROFILE_DERIVATION=proof)
    exec(compile(body, str(HERE / (name + ".py")) + ":whole2506",
                 "exec", dont_inherit=True, optimize=0), namespace)
