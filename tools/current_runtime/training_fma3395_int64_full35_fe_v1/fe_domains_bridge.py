"""Bind unchanged FE domains to the complete I64 argument successor image.

The parent FE proof remains an unmodified, physically read implementation.
Both entire images are bound.  The only changed body is inverted in full,
then every transitive call from all original FE roots is followed without
the domain engine's abstraction or terminal stops.  This establishes that
the changed public argument helper is outside the full actual FE closure.
"""
from pathlib import Path
import gzip
import hashlib
import json
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = (11118177, "0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad")
PARENT = (11117679, "b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
PARENT_PATH = Path("/tmp/HeptaTorch-f32-tanh-vjp-fma-paired-v1/build/composed/aggregate.hepta")
TARGET = "ranknmm_restore_v1_previous_argument"
ORIGINAL_MODULE = (17966, "6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72")
ORIGINAL_LOCK = (1753, "adb996145d25a91e0299275f87b0455378e552eac1d0acace59792b3403880b4")
BEFORE = (1976, "a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2")
AFTER = (2474, "6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17")


def need(value, message):
    if not value:
        raise ValueError("complete I64 FE source bridge: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def checked(raw, expected, label):
    need(type(raw) is bytes and (len(raw), sha(raw)) == expected, label)
    return raw


def whole_inverse(source, parent, before, after, functions):
    checked(source, SOURCE, "entire actual physical I64 image")
    checked(parent, PARENT, "entire physical FMA parent image")
    checked(before, BEFORE, "entire original argument body")
    checked(after, AFTER, "entire I64 argument successor body")
    need(parent.count(before) == source.count(after) == 1
         and source.replace(after, before, 1) == parent
         and parent.replace(before, after, 1) == source,
         "whole source and whole single-function forward/inverse equality")
    actual, prior = functions(source), functions(parent)
    need(len(actual) == len(prior) == 3395 and list(actual) == list(prior)
         and actual[TARGET] == after and prior[TARGET] == before
         and [name for name in actual if actual[name] != prior[name]] == [TARGET],
         "the entire ordered3395 census and all3394 unchanged complete bodies")
    return actual, prior


def full_closure(actual, prior, linked, roots, leaves, calls):
    """No opaque validator, constructor, terminal or legacy alias is stopped."""
    todo, found = list(roots), {}
    need(TARGET not in roots, "the changed argument is not an original FE root")
    while todo:
        name = todo.pop()
        if name in found:
            continue
        need(name != TARGET, "changed public argument must be unreachable from every original FE root")
        if name in actual:
            body = actual[name]
            need(body == prior[name], "every entire transitive aggregate callee is unchanged: " + name)
            namespace = "aggregate"
        else:
            need(name in leaves and name in linked, "no missing or unclassified external FE callee: " + name)
            body = linked[name]
            namespace = "original-linked-rng03"
        successors = calls(body)
        found[name] = dict(namespace=namespace, **identity(body), calls=successors)
        todo.extend(successors)
    need(set(roots) <= found.keys() and not ({TARGET} & found.keys()), "the complete root and terminal census")
    return dict(roots=sorted(roots), functions={name: found[name] for name in sorted(found)},
                function_count=len(found), missing=[], terminal_boundaries_stopped=[],
                abstract_primitive_stops=[], canonical_alias_stops=[],
                all_reachable_bodies_byte_identical=True, changed_argument_unreachable=True)


def prove_bodies(source, canonical, support, owner, tombstone, names, *, bind=None):
    read = bind if bind is not None else lambda path: Path(path).read_bytes()
    checked(source, SOURCE, "entire actual physical I64 image")
    lock_raw = read(HERE / "bridge-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.full35-I64-FE.complete-bridge-lock.v1"
         and set(lock["files"]) == {"fe_domains_bridge.py", "before.hepta", "argument.hepta"},
         "the entire independent physical bridge source lock")
    locked = {}
    for name, pin in lock["files"].items():
        locked[name] = checked(read(HERE / name), (pin["bytes"], pin["sha256"]),
                               "whole physical bridge input: " + name)
    old_root = ROOT / "tools/current_runtime/fe97_source_domains_v1"
    original_lock = checked(read(old_root / "source-lock.json"), ORIGINAL_LOCK, "whole original FE12 helper lock")
    path = old_root / "source_domains.py"
    raw = checked(read(path), ORIGINAL_MODULE, "whole original physical FE source proof")
    original = types.ModuleType("_whole_original_FE97_before_I64_bridge")
    original.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), original.__dict__)
    parent = checked(read(PARENT_PATH), PARENT, "whole actual parent physically reread")
    actual, prior = whole_inverse(source, parent, locked["before.hepta"], locked["argument.hepta"], original.functions)
    checked(canonical, original.CANONICAL, "whole original canonical800 image")
    packed = checked(read(ROOT / original.CAPTURE_PATH), original.CAPTURE_GZIP, "whole original frozen1006 capture")
    capture_raw = gzip.decompress(packed)
    capture, old, selected_actual = original.validate_capture(capture_raw, canonical)
    requested = original.original_contracts(capture, owner, tombstone, names)
    need(TARGET not in selected_actual and TARGET not in requested,
         "the changed argument is outside both complete original domain inventories")
    for name, body in selected_actual.items():
        need(actual.get(name) == prior.get(name) == body,
             "each of all1006 physical successor/parent/capture bodies is identical: " + name)
    linked = original.functions(support)
    need(len(linked) == 18 and not original.LEAVES & actual.keys(),
         "complete separate original18 support and no aggregate replacement for its two leaves")
    closure = full_closure(actual, prior, linked, requested, original.LEAVES, original.calls)
    parent_proof = original.prove_bodies(parent, canonical, support, owner, tombstone, names,
                                       bind=read, capture_gzip=packed)
    need(parent_proof["status"] == "PASS_COMPLETE_FE97_ACTUAL_SOURCE_GATE"
         and parent_proof["actual_source_sha256"] == PARENT[1]
         and parent_proof["selected_functions"] == 99
         and parent_proof["aggregate_functions"] == 97
         and parent_proof["linked_support_functions"] == 2
         and parent_proof["changed_body_count"] == 9
         and parent_proof["unknown_names_discarded"] is False
         and parent_proof["historical_bodies_substituted_for_actual_bodies"] is False,
         "the complete unmodified original FE domains returned with all obligations")
    for name, prior_raw in locked.items():
        need(read(HERE / name) == prior_raw, "whole bridge source unchanged after all proofs")
    need(read(HERE / "bridge-lock.json") == lock_raw and read(path) == raw
         and read(old_root / "source-lock.json") == original_lock
         and read(PARENT_PATH) == parent,
         "all complete original proof/lock/physical parent bytes unchanged")
    result = dict(parent_proof)
    result.update(
        schema="heptatorch.fe97-source-domains.I64-actual-source-gate.v1",
        actual_source_sha256=sha(source), actual_image=identity(source),
        complete_original_FMA_source_domain_proof=parent_proof,
        complete_I64_single_argument_bridge=dict(
            actual_source=identity(source), parent_source=dict(path=str(PARENT_PATH), **identity(parent)),
            target=TARGET, before=identity(locked["before.hepta"]), after=identity(locked["argument.hepta"]),
            whole_forward_and_inverse_equal=True, all3394_other_bodies_byte_identical=True,
            all1006_proof_bodies_byte_identical=True, full_transitive_closure=closure,
            entire_original_FE12_helper_lock=identity(original_lock),
            whole_original_FE_proof_executed=True,
            original_domain_predicates_and_refusals_unchanged=True,
            numerical_qualification_transferred=False),
        physical_actual_source_and_complete_support_bound=True,
        historical_bodies_substituted_for_actual_bodies=False,
        physical_cold_build_bound=False, native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False)
    return result
