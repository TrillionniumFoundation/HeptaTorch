"""Strict FE97 source-domain bridge for the original two FE owner packets.

The public entry requires the entire actual image and the original linked unit.
The frozen-capture entry is an independent source review, never live build or
numerical qualification. Every changed prefix is proved again on each call.
"""
from pathlib import Path
import difflib
import gzip
import hashlib
import json
import re
import types

HERE = Path(__file__).resolve().parent
CAPTURE_PATH = "tools/current_runtime/training_f32_tanh_vjp_fma_full35_v2/evidence/complete-current-source-recovery-v1/complete-constructor-and-FE-bodies.json.gz"
CAPTURE_GZIP = (742919, "03d2e1ada23dfaa5fc533f53d06ba6b1d6fa9b7295458b58f325a65f4a4d892b")
CAPTURE_RAW = (4692002, "921550b748199fddf80204a2cb6d1e7f8c3a3319a49ee4810ddde1527f7918da")
SOURCE = (11117679, "b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
CANONICAL = (2664217, "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
OWNER_SHA = "1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54"
TOMBSTONE_SHA = "5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262"
CHANGED = [
 "dtype_original_graph_node_release", "gradient_binding", "retained_publish_original",
 "retained_row_release_original", "scalar_previous_typed_from_wire", "tensor_row_release",
 "to_view_base_release", "typed_descriptor", "valid",
]
LEAVES = {"round_f16", "round_bf16"}
LEAF_OPERATIONS = {
 "const","bit.and","bit.or","bool.and","bool.or","compare.eq","compare.ne",
 "compare.ge","compare.gt","compare.lt","int.add.wrap","int.sub.wrap",
 "int.shl.checked","int.shr.checked","select",
}


def need(value, message):
    if not value:
        raise ValueError("complete FE97 source domains: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def checked(raw, expected, label):
    need(type(raw) is bytes and len(raw) == expected[0] and sha(raw) == expected[1], label)
    return raw


def functions(raw):
    found = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    result = {m[1].decode("ascii"): m[0] for m in found}
    need(result and len(result) == len(found), "complete unique function inventory")
    return result


def calls(raw):
    return [n.decode("ascii") for n in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', raw)]


def selected_names(owner, tombstone):
    return sorted(set([
        *owner["function_identities"], *tombstone["functions"], "half_mul_cast",
        *[n for ns in owner["pure_subtrees_without_descriptor_constructors"].values() for n in ns],
    ]))


def whole_edits(old, new):
    """Keep every byte in both directions; a hunk must occur exactly once."""
    a, b = old.decode("ascii").splitlines(True), new.decode("ascii").splitlines(True)
    groups = list(difflib.SequenceMatcher(None, a, b, autojunk=False).get_grouped_opcodes(3))
    edits = []
    for group in groups:
        edits.append(dict(old="".join(a[group[0][1]:group[-1][2]]),
                          new="".join(b[group[0][3]:group[-1][4]])))
    rebuilt = old.decode("ascii")
    for edit in edits:
        need(rebuilt.count(edit["old"]) == 1, "unique complete forward body hunk")
        rebuilt = rebuilt.replace(edit["old"], edit["new"])
    need(rebuilt.encode() == new, "entire forward body equality")
    for edit in reversed(edits):
        need(rebuilt.count(edit["new"]) == 1, "unique complete inverse body hunk")
        rebuilt = rebuilt.replace(edit["new"], edit["old"])
    need(rebuilt.encode() == old, "entire original body recovered")
    return dict(original=identity(old), actual=identity(new), edits=edits)


def package(bind=None):
    read = bind if bind is not None else lambda p: Path(p).read_bytes()
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.fe97-source-domains.source-lock.v1", "source lock schema")
    raw = {}
    for name, expected in lock["files"].items():
        need("/" not in name and name.endswith((".py", ".json")), "closed local source name")
        raw[name] = read(HERE / name)
        checked(raw[name], (expected["bytes"], expected["sha256"]), "complete helper: " + name)
    need(sha(raw["owner-contract.json"]) == OWNER_SHA
         and sha(raw["tombstone-contract.json"]) == TOMBSTONE_SHA
         and sha(raw["basis-fe_routes.py"]) == "82deed4509ad86400edb7bd4b8b6d843080b0d57c363d69409ca540604a732ac",
         "the complete original FE routes and both unmodified source contracts")
    derivation = json.loads(raw["guard-derivation.json"])
    for name, basis, key in (
        ("domain_guard.py", "bounded_guard.py", "guard"),
        ("domain_partition.py", "fe_partition.py", "partition"),
    ):
        part = derivation[key]
        need(sha(raw[basis]) == part["basis"] and sha(raw[name]) == part["candidate"],
             "whole guard/partition derivation endpoints")
        rebuilt = raw[basis].decode()
        for edit in part["edits"]:
            need(rebuilt.count(edit["old"]) == 1, "guard forward unique")
            rebuilt = rebuilt.replace(edit["old"], edit["new"])
        need(rebuilt.encode() == raw[name], "whole guard/partition forward equality")
        for edit in reversed(part["edits"]):
            need(rebuilt.count(edit["new"]) == 1, "guard inverse unique")
            rebuilt = rebuilt.replace(edit["new"], edit["old"])
        need(rebuilt.encode() == raw[basis], "whole original guard/partition inverse")
    need(derivation["original_limits_preserved"] ==
         dict(max_steps=4096, max_depth=128, maximum_leaves=64, maximum_attempts=255),
         "unchanged original explicit exploration bounds")
    partition = types.ModuleType("_fe97_partition")
    partition.__file__ = str(HERE / "domain_partition.py")
    exec(compile(raw["domain_partition.py"], partition.__file__, "exec", dont_inherit=True, optimize=0),
         partition.__dict__)
    guard = partition.load_guard()
    engine = types.ModuleType("_fe97_private_engine")
    engine.__file__ = str(HERE / "engine.py")
    exec(compile(raw["engine.py"], engine.__file__, "exec", dont_inherit=True, optimize=0), engine.__dict__)
    return raw, derivation, partition, guard, engine


def validate_capture(capture_raw, canonical):
    checked(capture_raw, CAPTURE_RAW, "complete actual-source export")
    checked(canonical, CANONICAL, "complete separate canonical800 source")
    capture = json.loads(capture_raw)
    old = functions(canonical)
    need(len(old) == 800 and len(capture["actual"]) == 1006
         and len(capture["historical"]) == 122 and len(capture["linked"]) == 18,
         "all three complete inventories retained")
    need((capture["actual_source"]["bytes"], capture["actual_source"]["sha256"]) == SOURCE,
         "the actual fixed FMA source identity")
    for namespace in ("actual", "historical", "linked"):
        for name, row in capture[namespace].items():
            body = row["body"].encode("ascii")
            need(identity(body) == dict(bytes=row["bytes"], sha256=row["sha256"])
                 and calls(body) == row["calls"]
                 and body.startswith(("fn " + name + "(").encode()),
                 "complete body and ordered call identity: " + namespace + "/" + name)
            if namespace == "historical":
                need(body == old[name], "entire historical body independently equals canonical800: " + name)
    actual = {n: r["body"].encode() for n, r in capture["actual"].items()}
    return capture, old, actual


def original_contracts(capture, owner, tombstone, names):
    requested = sorted(set(names))
    need(owner == capture["fe_contract"] and tombstone == capture["tombstone_contract"],
         "the full original contracts, with no changed expectations")
    need(owner["schema"] == "heptatorch.half-addsub.exact-fe-allocation-path.v2"
         and tombstone["schema"] == "heptatorch.current800-half-FE-owner-source-contract.v1",
         "original contract schemas")
    need(owner["source_sha256"] == CANONICAL[1] == tombstone["source"]["sha256"],
         "original source contract identities")
    need(requested == selected_names(owner, tombstone) and len(requested) == 99,
         "exactly the complete original99 selected functions")
    need(tombstone["exact_scope"] == {
        "left":{"dtype":[5,6],"raw_words":[1,2],"shape":[2]},
        "operation":1,"packet_bytes":228,
        "requests":["same-frame-half-FE-binary-5","same-frame-half-FE-binary-6"],
        "requires_grad":False,
        "right":{"dtype":0,"raw_words":[1065353216,2147483648],"shape":[2]}},
         "the original two packets and all their original constants")
    need(len(tombstone["expected_descriptor_words"]) == 84
         and len(tombstone["constructor_sequence"]) == 3,
         "the complete source-derived descriptor state and original three allocations")
    return requested


def prove_capture(capture_raw, canonical, owner, tombstone, names, *, bind=None):
    """Source review on the exact frozen physical export; no cold/native claim."""
    source_files, guard_derivation, partition, guard, engine = package(bind)
    capture, old, actual = validate_capture(capture_raw, canonical)
    requested = original_contracts(capture, owner, tombstone, names)
    aggregate = sorted(set(requested) - LEAVES)
    need(len(aggregate) == 97 and set(requested) - set(old) == LEAVES
         and set(requested) - set(actual) == LEAVES, "original97 + two linked-only leaves")
    changed = sorted(n for n in aggregate if actual[n] != old[n])
    need(changed == CHANGED, "all88 unchanged bodies and exactly the nine explicit successors")
    for name, expected in owner["function_identities"].items():
        b = old[name]
        need(expected == dict(bytes=len(b), sha256=sha(b), calls=calls(b)),
             "original allocation/publication/cleanup entire body: " + name)
    for name, expected in tombstone["functions"].items():
        b = old[name]
        need(expected["bytes"] == len(b) and expected["sha256"] == sha(b)
             and expected["calls"] == sorted(set(calls(b))), "original84-word retirement body: " + name)
    # These are the only abstract readers. Their complete byte bodies and
    # descriptor/slot constructors remain the original source, separately
    # pinned by the original contracts and actual source.
    primitive_basis = (
        "dptr", "getw", "so_uget", "object_address", "so_slot_lookup",
        "so_slot_at", "so_handle", "so_slot_new", "descriptor_page",
        "scalar_previous_typed_descriptor", "alloc",
    )
    for name in primitive_basis:
        need(actual[name] == old[name], "complete original allocation/reader primitive: " + name)
    edits = {n: whole_edits(old[n], actual[n]) for n in
             ("retained_publish_original", "scalar_previous_typed_from_wire", "to_view_base_release")}
    need({n:len(v["edits"]) for n,v in edits.items()} == {
        "retained_publish_original":2, "scalar_previous_typed_from_wire":1, "to_view_base_release":1},
         "all and only the complete 2+1+1 body changes")
    engine.configure(capture, old, guard, partition)
    proof = engine.run_all()
    controls = types.ModuleType("_fe97_corruption_controls")
    controls.__file__ = str(HERE / "corruption_controls.py")
    exec(compile(source_files["corruption_controls.py"], controls.__file__, "exec", dont_inherit=True, optimize=0),
         controls.__dict__)
    corruption = controls.run(capture, old, partition.load_guard, partition, source_files["engine.py"])
    # The dynamic slot/index/incarnation/extent values remain opaque. The
    # relation between their rows is the original source-derived postcondition
    # of successful T/S/V allocation, not a witness copied from native output.
    primitive_contract = dict(
        basis_sha256={n:sha(actual[n]) for n in primitive_basis},
        dptr="the allocated descriptor page and original index; no guessed numeric address",
        owner_lookup="exact kind1/2/3 allocated handles and their source-derived live rows",
        handle_algebra="generation<<32 | kind<<24 | slot; 1<=generation<=0xffffffff, 1<=slot<=slots<=0xffffff",
        lookup_algebra="the original so_slot_lookup checks kind, slot, generation and live=1 before returning its row",
        descriptor_state="all84 original constructor words, with live304=owned240=1 and public200=0 immediately before GC",
        gc_order="graph_collect_since clears424/432; graph_node_release clears608/624/632; tensor row release precedes final live304=0",
        readable_locations="only header0/header8/header4088, one entire672-byte descriptor and its three64-byte owner rows",
        unknown_reader_arguments_rejected=True, writes_rejected_except_identical_publication_write=True,
        owner_predicate_and_tombstone_expected_values_unchanged=True,
        no_dynamic_identity_from_native_output=True,
    )
    report = dict(
        schema="heptatorch.fe97-source-domains.complete-capture-proof.v1",
        status="PASS_COMPLETE_NINE_SOURCE_DOMAINS_ON_FROZEN_CAPTURE",
        source=identity(capture_raw), actual_image=dict(bytes=SOURCE[0],sha256=SOURCE[1]),
        canonical_source=identity(canonical), selected_functions=99,
        unchanged_selected_functions={n:sha(actual[n]) for n in aggregate if n not in changed},
        changed_selected_functions={n:identity(actual[n]) for n in changed},
        whole_body_edits=edits, guard_derivation=guard_derivation,
        primitive_contract=primitive_contract, source_domain_proof=proof,
        corruption_controls=corruption,
        captured_namespaces=dict(actual=1006,historical=122,linked=18,merged=False),
        physical_cold_build_bound=False, original_numeric_predicates_still_required=True,
        numerical_qualification_transferred=False, native_execution_performed=False,
        Torch_executed=False,
    )
    for name, raw in source_files.items():
        need((HERE/name).read_bytes() == raw, "helper unchanged through complete proof: " + name)
    return report


def prove_bodies(source, canonical, support, owner, tombstone, names, *, bind=None,
                 capture_gzip=None):
    """Called by the explicit successor of the complete original FE source gate."""
    checked(source, SOURCE, "entire actual physical FMA image")
    checked(canonical, CANONICAL, "entire canonical800 image")
    if capture_gzip is None:
        repository = HERE.parents[2]
        read = bind if bind is not None else lambda p: Path(p).read_bytes()
        capture_gzip = read(repository / CAPTURE_PATH)
    checked(capture_gzip, CAPTURE_GZIP, "complete immutable current1006 archive")
    capture_raw = gzip.decompress(capture_gzip)
    capture, old, selected_actual = validate_capture(capture_raw, canonical)
    actual, linked = functions(source), functions(support)
    need(len(actual) == 3395 and len(linked) == 18, "whole actual3395 + separate original18 linked unit")
    for name, body in selected_actual.items():
        need(actual.get(name) == body, "entire actual helper from the physical image: " + name)
    unit = owner["support_unit"]
    need(unit["path"] == "tools/current_runtime/source/units/rng03.hepta"
         and len(support) == unit["bytes"] and sha(support) == unit["sha256"],
         "the complete original linked support unit")
    need(not (LEAVES & set(actual)) and set(owner["support_function_identities"]) == LEAVES,
         "only the two linked-only leaves")
    actual_calls = {n:calls(b) for n,b in actual.items()}
    leaves = {}
    for name in sorted(LEAVES):
        b = linked[name]
        operations = sorted({o.decode() for o in re.findall(rb'^\s+\w+:\w+\s*=\s*([A-Za-z0-9_.]+)\(',b,re.M)})
        row = dict(bytes=len(b),sha256=sha(b),calls=calls(b),
                   signature=b.splitlines()[0].decode(),operations=operations)
        need(row == owner["support_function_identities"][name] and not row["calls"]
             and set(operations) <= LEAF_OPERATIONS, "complete original scalar-only linked leaf: " + name)
        leaves[name] = row
        actual_calls[name] = row["calls"]
    requested = selected_names(owner,tombstone)
    subtrees = {}
    for root, original in owner["pure_subtrees_without_descriptor_constructors"].items():
        expected = set(original) | ({"rankn_previous_valid"} if "valid" in original else set())
        todo, visited = [root], set()
        while todo:
            name = todo.pop()
            if name in visited:
                continue
            need(name in actual_calls and name in expected,
                 "entire actual scalar/layout closure without discarded callees: " + name)
            visited.add(name)
            todo.extend(actual_calls[name])
        need(visited == expected and not visited & {
            "typed_descriptor","scalar_previous_typed_descriptor","typed_from_wire","scalar_previous_typed_from_wire"},
             "all original pure subtree functions and only the proved valid alias")
        subtrees[root] = sorted(visited)
    proof = prove_capture(capture_raw, canonical, owner, tombstone, names, bind=bind)
    proof.update(
        schema="heptatorch.fe97-source-domains.actual-source-gate.v1",
        status="PASS_COMPLETE_FE97_ACTUAL_SOURCE_GATE",
        actual_functions=3395, canonical_functions=800,
        selected_functions=99, aggregate_functions=97, linked_support_functions=2,
        actual_source_sha256=sha(source), canonical_source_sha256=sha(canonical),
        actual_linked_support_leaves=leaves,
        actual_pure_subtrees_without_descriptor_constructors=subtrees,
        unknown_names_discarded=False, changed_bodies_admitted=True,
        changed_body_count=9, historical_bodies_substituted_for_actual_bodies=False,
        physical_actual_source_and_complete_support_bound=True,
        physical_cold_build_bound=False,
    )
    return proof
