"""Exact allocator-profile adapter for complete original95 Owner observations.

The historical power-of-two observer remains a separately retained baseline.
Only its two pool-domain assertion sites change here. Numerical and resource recipes,
all other Owner predicates and the two reused entry children remain unchanged.
"""
import ast
import hashlib
import json
from pathlib import Path
import re
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"
OWNERS_PATH = "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
OWNERS_SHA = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
PROFILE = "fixed-canonical2483-pool-growth-v1"
HELPER = "def _current_allocator_pool_capacity(pool):\n    \"\"\"Membership in the complete fixed native Owner growth sequence.\"\"\"\n    if type(pool) is not int or not 131072 <= pool <= (1 << 30) or pool & 15:\n        return False\n    current = 131072\n    while current < pool:\n        increment = current if current <= 131072 else current >> 1\n        remaining = (1 << 30) - current\n        bounded = remaining if increment > remaining else increment\n        aligned = (bounded + 15) & ~15\n        following = current + aligned\n        if not current < following <= (1 << 30) or following & 15:\n            return False\n        current = following\n    return current == pool\n"


def need(condition, message):
    if not condition:
        raise ValueError("current allocator Owner profile: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def functions(raw):
    text = raw.decode()
    found = list(re.finditer(r"^fn (\w+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end(?:\n|$)", text, re.MULTILINE))
    need(len({match.group(1) for match in found}) == len(found), "unique complete HIA bodies")
    return {match.group(1): match.group(0).encode() for match in found}


def bind_allocator(build, inputs):
    contract = json.loads(inputs.bind(HERE / "pool-source-contract.json"))
    source = inputs.bind(Path(build) / "runtime.hepta", SOURCE, 7734059)
    image = inputs.bind(Path(build) / "heptatorch", IMAGE, 9396224)
    selected_owners = inputs.bind(Path(build) / "owners.hepta", OWNERS_SHA, 19708)
    source_owners = inputs.bind(ROOT / OWNERS_PATH, OWNERS_SHA, 19708)
    need(selected_owners == source_owners, "actual cold owners unit equals the complete fixed initializer")
    runtime = functions(source)
    owner = functions(selected_owners)
    need(len(runtime) == 2483 and len(owner) == 10, "all complete runtime and Owner-support definitions")
    rows = []
    for spec in contract["functions"]:
        raw = (owner if spec["unit"] == "owners" else runtime)[spec["name"]]
        need(raw == spec["source"].encode() and identity(raw) == spec["identity"],
             "entire fixed initializer/growth/header/clone definition " + spec["name"])
        rows.append(dict(name=spec["name"], unit=spec["unit"], **identity(raw)))
    need(len(rows) == 11 and len({row["name"] for row in rows}) == 11, "all eleven allocator-chain definitions")
    need(contract["actual_runtime"] == identity(source)
         and contract["actual_image"] == identity(image)
         and contract["owners"] == identity(selected_owners), "whole actual allocator profile identities")
    return dict(profile=PROFILE, actual_runtime=identity(source), actual_image=identity(image),
        owners=identity(selected_owners), complete_functions=rows, initial_slots=64, initial_pool=131072,
        whole_actual_sources_bound=True, native_allocator_changed=False)


def named_python_bodies(raw):
    tree = ast.parse(raw)
    return [(node.name, ast.get_source_segment(raw.decode(), node))
            for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]


def adapt(kind, legacy, current, inputs, output):
    original = inputs.bind(Path(legacy.__file__))
    before = '    need(0 < pool <= 1 << 30 and pool & (pool - 1) == 0, "pool-capacity")\n'
    after = '    need(_current_allocator_pool_capacity(pool), "pool-capacity-current-allocator")\n'
    snapshot_before = "    need(0 < slots <= 65536 and slots & (slots - 1) == 0 and 0 < pool <= 1 << 30\n         and pool & (pool - 1) == 0, \"snapshot-capacity\")\n"
    snapshot_after = "    need(0 < slots <= 65536 and slots & (slots - 1) == 0\n         and _current_allocator_pool_capacity(pool), \"snapshot-capacity\")\n"
    anchor = "def _parent_decode_owner(raw, pointer=0):\n"
    edits = [
        ("replace only the obsolete decoded pool-domain assertion", before, after),
        ("replace only the obsolete snapshot pool-domain assertion", snapshot_before, snapshot_after),
        ("insert the exact fixed allocator sequence predicate", anchor, HELPER + "\n\n" + anchor),
    ]
    changed_definitions = {
        "_parent_decode_owner": (before.rstrip("\n"), after.rstrip("\n")),
        "_parent_verify_snapshot": (snapshot_before.rstrip("\n"), snapshot_after.rstrip("\n")),
    }
    derived, inverse = current.inverse(original, edits, kind + "_owner_current_pool2483.py")
    old_bodies = named_python_bodies(original)
    new_bodies = named_python_bodies(derived)
    need(len(new_bodies) == len(old_bodies) + 1, "one additional pure pool helper")
    without_helper = [row for row in new_bodies if row[0] != "_current_allocator_pool_capacity"]
    need(len(without_helper) == len(old_bodies), "all complete original function and class bodies retained")
    changed = []
    for old, new in zip(old_bodies, without_helper):
        need(old[0] == new[0], "same full original declaration order")
        if old != new:
            need(old[0] in changed_definitions, "only the two declared pool-domain assertion sites")
            old_predicate, new_predicate = changed_definitions[old[0]]
            need(old[1].count(old_predicate) == 1
                 and old[1].replace(old_predicate, new_predicate, 1) == new[1],
                 "each changed definition differs only at its full pool-domain predicate")
            changed.append(old[0])
    need(changed == ["_parent_decode_owner", "_parent_verify_snapshot"],
         "both decoded and snapshot pool-domain assertions changed explicitly")
    path = current.emit(Path(output) / (kind + "_owner_current_pool2483.py"), derived, inputs)
    value = current.module(path, inputs, name="pool95_" + kind + "_owner_" + sha(derived)[:16])
    need(value.SOURCE is None and value.IMAGE is None, "new Owner is initially unbound")
    value.F64_SOURCE_SHA256 = SOURCE
    value.bind_profile(SOURCE, IMAGE, 2483)
    original_bound_profile = value.PROFILE
    value.PROFILE += "/" + PROFILE
    need(value.SOURCE == SOURCE and value.IMAGE == IMAGE
         and legacy.SOURCE == SOURCE and legacy.IMAGE == IMAGE, "same complete actual image")
    proof = dict(profile=PROFILE, original_bound_profile=original_bound_profile,
        current_bound_profile=value.PROFILE, path=str(path), original_path=str(Path(legacy.__file__)),
        source_inverse=inverse, complete_original_definitions=len(old_bodies),
        modified_original_definitions=changed, added_helper=identity(HELPER.encode()),
        changed_pool_predicate_sites=[dict(definition=name, before=pair[0], after=pair[1])
                                      for name, pair in changed_definitions.items()],
        all_other_original_Owner_predicates_unchanged=True,
        original_power_of_two_predicate_retained_in_legacy_file=True,
        original_numerical_and_resource_predicates_unchanged=True,
        original_allocator_changed=False, historical_failure_reclassified=False)
    return value, proof


def source_controls(owner):
    predicate = owner._current_allocator_pool_capacity
    accepted, transitions, value = [], [], 131072
    while True:
        need(predicate(value), "every exactly reachable aligned capacity accepted")
        accepted.append(value)
        if value == 1 << 30:
            break
        increment = value if value <= 131072 else value >> 1
        remaining = (1 << 30) - value
        bounded = min(increment, remaining)
        following = value + ((bounded + 15) // 16) * 16
        need(value < following <= 1 << 30, "bounded strictly advancing actual HIA increment")
        transitions.append(dict(before=value, increment=increment, remaining=remaining,
                                bounded=bounded, aligned=(bounded + 15) // 16 * 16, after=following))
        value = following
    need(accepted[:4] == [131072, 262144, 393216, 589824], "original initializer and both growth regimes")
    invalid = [False, None, 131072.0, "131072", -1, 0, 15, 16, 65536, 131071,
               131073, 262160, 393200, 393217, 524288, 589808, 589825,
               (1 << 30) + 16, (1 << 64) - 1]
    rejected = []
    for item in invalid:
        need(not predicate(item), "exactly invalid capacity refused")
        rejected.append(dict(type=type(item).__name__, value=item))
    prefix_controls = []
    for item in invalid:
        if type(item) is not int or item < 0:
            continue
        raw = bytearray(owner.BASE + 128)
        raw[64:72] = b"HTSINT02"
        raw[owner.BASE:owner.BASE + 8] = b"HTOSIN02"
        for offset, word in ((8, 1), (owner.BASE + 8, 2), (owner.BASE + 16, 4),
                             (owner.BASE + 24, item), (owner.BASE + 48, 1)):
            struct.pack_into("<Q", raw, offset, word)
        try:
            owner._parent_decode_owner(bytes(raw), 1)
        except AssertionError as error:
            need(len(error.args) == 1 and isinstance(error.args[0], dict)
                 and error.args[0].get("observer_rule") == "pool-capacity-current-allocator",
                 "actual complete decoder rejects at its exact new pool-domain predicate")
            prefix_controls.append(dict(pool=item, rejection=error.args[0]))
        else:
            raise ValueError("invalid pool escaped the actual complete Owner decoder")
    snapshot_controls = []
    for item in accepted + invalid:
        snapshot = dict(schema=owner.SCHEMA, profile=owner.PROFILE,
            source_sha256=owner.SOURCE, native_sha256=owner.IMAGE,
            header=dict(slots=64, pool=item), tables={}, nodes={}, length=1)
        expected_rule = "snapshot-size-formula" if predicate(item) else "snapshot-capacity"
        try:
            owner._parent_verify_snapshot(snapshot)
        except AssertionError as error:
            need(len(error.args) == 1 and isinstance(error.args[0], dict)
                 and error.args[0].get("observer_rule") == expected_rule,
                 "actual full snapshot reader applies current capacity then unchanged size rule")
            snapshot_controls.append(dict(pool_type=type(item).__name__, pool=item,
                capacity_admitted=predicate(item), expected_rule=expected_rule,
                rejection=error.args[0], complete_snapshot_success=False))
        else:
            raise ValueError("incomplete control snapshot escaped the actual original size rule")
    slot_controls = []
    for slots in (0, 3, 65537, 131072):
        snapshot = dict(schema=owner.SCHEMA, profile=owner.PROFILE,
            source_sha256=owner.SOURCE, native_sha256=owner.IMAGE,
            header=dict(slots=slots, pool=589824), tables={}, nodes={}, length=1)
        try:
            owner._parent_verify_snapshot(snapshot)
        except AssertionError as error:
            need(len(error.args) == 1 and isinstance(error.args[0], dict)
                 and error.args[0].get("observer_rule") == "snapshot-capacity",
                 "the original bounded power-of-two slot predicate remains enforced")
            slot_controls.append(dict(slots=slots, rejection=error.args[0]))
        else:
            raise ValueError("invalid slot count escaped the actual original snapshot predicate")
    return dict(profile=PROFILE, reachable_capacities=accepted, exact_native_growth_transitions=transitions,
        negative_values=rejected, actual_complete_decoder_negative_controls=prefix_controls,
        actual_snapshot_capacity_prefix_controls=snapshot_controls,
        original_slot_capacity_controls=slot_controls,
        source_only=True, synthetic_refusal_controls=True, native_executed=False,
        successful_actual_Owner_observation_inferred=False,
        full_runtime_qualification_granted=False)
